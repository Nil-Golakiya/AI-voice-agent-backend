import asyncio
import base64
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Tuple

from fastapi import Body, FastAPI, File, Form, HTTPException, UploadFile
from google import genai
from google.genai.types import GenerateContentConfig

from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

import config


_PROMPT_FILE = Path(__file__).resolve().parent / "prompts.txt"


def _get_system_prompt() -> str:
    """Read system prompt from prompts.txt."""
    if _PROMPT_FILE.exists():
        return _PROMPT_FILE.read_text(encoding="utf-8").strip()
    return ""

# Lazy-load Faster-Whisper to avoid slow startup; load on first request
_whisper_model = None

app = FastAPI(
    title="Voice AI API",
    description="Local CPU-only: STT (Faster-Whisper) -> Gemini -> TTS (Piper)",
    version="1.0.0",
)

# Allow browser requests from any origin (Nginx or direct)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_whisper_model():
    """Load Faster-Whisper model once and reuse (CPU-friendly)."""
    global _whisper_model
    if _whisper_model is None:
        from faster_whisper import WhisperModel
        config.WHISPER_MODELS_DIR.mkdir(parents=True, exist_ok=True)
        _whisper_model = WhisperModel(
            config.WHISPER_MODEL,
            device="cpu",
            compute_type="int8",
            download_root=str(config.WHISPER_MODELS_DIR),
        )
    return _whisper_model


def transcribe_whisper(audio_bytes: bytes) -> str:
    """
    Run Faster-Whisper Speech-to-Text on raw audio bytes (WAV expected).
    Returns transcribed text.
    """
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        path = f.name
    try:
        model = get_whisper_model()
        segments, _ = model.transcribe(path, language=None)
        return " ".join(s.text for s in segments).strip() if segments else ""
    finally:
        Path(path).unlink(missing_ok=True)


def call_gemini(prompt: str) -> str:
    """
    Send user text to Gemini API and return assistant reply.
    Uses config.GEMINI_MODEL and config.GEMINI_API_KEY.
    """
    if not config.GEMINI_API_KEY:
        return "Gemini API key not set. Add GEMINI_API_KEY to .env."
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    config_kwargs: dict = {"temperature": 0.7}
    prompt_text = _get_system_prompt()
    if prompt_text:
        config_kwargs["system_instruction"] = prompt_text
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=GenerateContentConfig(**config_kwargs),
    )
    if not response or not response.text:
        return "No response from Gemini."
    return response.text.strip()


def tts_piper(text: str) -> bytes:
    """
    Convert text to speech using Piper binary (subprocess).
    Returns WAV bytes. Piper expects stdin with text and writes WAV to stdout or file.
    """
    piper_bin = Path(config.PIPER_BIN_PATH)
    voice_path = Path(config.PIPER_VOICE_PATH)
    if not piper_bin.exists():
        raise FileNotFoundError(
            f"Piper binary not found: {piper_bin}. Run scripts/download_models.py"
        )
    if not voice_path.exists():
        raise FileNotFoundError(
            f"Piper voice not found: {voice_path}. Run scripts/download_models.py"
        )
    
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as out:
        out_path = out.name
    try:
        proc = subprocess.run(
            [
                str(piper_bin),
                "--model", str(voice_path),
                "--output_file", out_path,
            ],
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=30,
            cwd=str(piper_bin.parent),
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"Piper failed: {proc.stderr.decode('utf-8', errors='replace')}"
            )
        return Path(out_path).read_bytes()
    finally:
        Path(out_path).unlink(missing_ok=True)


def _run_text_pipeline_sync(text: str, generate_audio: bool) -> Tuple[str, Optional[str]]:
    """Run text -> Gemini -> optional TTS in a thread (blocking). Returns (reply_text, audio_b64)."""
    try:
        reply_text = call_gemini(text)
    except Exception as e:
        reply_text = f"Gemini error: {e}"
    audio_b64: Optional[str] = None
    if generate_audio:
        try:
            wav_bytes = tts_piper(reply_text)
            audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
        except Exception as e:
            reply_text += f" (TTS failed: {e})"
    return (reply_text, audio_b64)


def _run_voice_pipeline_sync(
    content: bytes, generate_audio: bool
) -> Tuple[str, str, Optional[str]]:
    """Run audio -> STT -> Gemini -> optional TTS in a thread (blocking). Returns (transcript, reply_text, audio_b64)."""
    transcript = transcribe_whisper(content)
    if not transcript:
        return ("", "I didn't hear any speech. Try again.", None)
    try:
        reply_text = call_gemini(transcript)
    except Exception as e:
        reply_text = f"Gemini error: {e}"
    audio_b64: Optional[str] = None
    if generate_audio:
        try:
            wav_bytes = tts_piper(reply_text)
            audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
        except Exception as e:
            reply_text += f" (TTS failed: {e})"
    return (transcript, reply_text, audio_b64)



@app.get("/api/health")
async def health():
    """Health check for Nginx and monitoring. worker_port identifies which instance answered (for load-balancing tests)."""
    return {"status": "ok", "service": "voice-ai", "worker_port": config.BACKEND_PORT}


class TextInput(BaseModel):
    text: str
    generate_audio: bool = True


@app.post("/api/text")
async def text_pipeline(body: TextInput = Body(...)):
    """
    Text-only pipeline: user text -> Gemini -> optional TTS.
    Blocking work runs in a thread pool so the event loop can handle other requests.
    """
    text = (body.text or "").strip()
    if not text:
        raise HTTPException(400, "Empty text")
    reply_text, audio_b64 = await asyncio.to_thread(
        _run_text_pipeline_sync, text, body.generate_audio
    )
    return {"reply_text": reply_text, "audio_base64": audio_b64}


@app.post("/api/voice")
async def voice_pipeline(
    audio: UploadFile = File(...),
    generate_audio: str = Form("true"),
):
    """
    Full pipeline: receive WAV audio -> STT -> Gemini -> optional TTS.
    Blocking work (Whisper, Gemini, Piper) runs in a thread pool so the event loop can handle other requests.
    """
    content = await audio.read()
    if not content:
        raise HTTPException(400, "Empty audio file")

    do_tts = generate_audio.strip().lower() in ("true", "1", "yes")
    try:
        transcript, reply_text, audio_b64 = await asyncio.to_thread(
            _run_voice_pipeline_sync, content, do_tts
        )
    except Exception as e:
        raise HTTPException(500, f"Pipeline failed: {e}")

    if not transcript:
        return {
            "transcript": "",
            "reply_text": reply_text,
            "audio_base64": None,
        }

    return {
        "transcript": transcript,
        "reply_text": reply_text,
        "audio_base64": audio_b64,
    }