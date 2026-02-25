import os
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

# --- Paths (project root = directory containing this file) ---
PROJECT_ROOT = Path(__file__).resolve().parent
MODELS_DIR = PROJECT_ROOT / "models"
WHISPER_MODELS_DIR = MODELS_DIR / "whisper"
PIPER_DIR = MODELS_DIR / "piper"

# --- Gemini API (required for LLM responses) ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_API_BASE = os.getenv(
    "GEMINI_API_BASE",
    "https://generativelanguage.googleapis.com/v1",).rstrip("/")

# --- Whisper STT (CPU) ---
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")

# --- Piper TTS ---
PIPER_BIN_PATH = os.getenv("PIPER_BIN_PATH") or str(PIPER_DIR / "piper.exe")
PIPER_VOICE_PATH = os.getenv("PIPER_VOICE_PATH") or str(
    PIPER_DIR / "voices" / "en_US-lessac-medium.onnx"
)

# --- Server ---
BACKEND_HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "8000"))
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")