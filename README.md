# Local CPU-Only Voice AI System

Browser-accessible voice AI: **microphone → Whisper (STT) → Gemini API → Piper (TTS) → playback**. Runs on Windows (and optionally other OS) with **no GPU and no containers**.

## Features

- **Universal browser access**: Use from Windows, macOS, Linux, Android, or iPhone.
- **Microphone + audio playback** in the browser (Streamlit UI).
- **CPU-only Whisper** (tiny/base) for speech-to-text.
- **Lightweight local TTS** with Piper.
- **FastAPI backend** with multiple workers; **Nginx** reverse proxy on port 80.
- **No Docker, no GPU** required.

## Quick Start (Windows)

1. **Python 3.10+**, create venv, install deps:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Download models**:
   ```powershell
   python scripts/download_models.py
   ```
3. **Configure**: Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
4. **Run** (two terminals):
   - Backend: `uvicorn backend:app --host 0.0.0.0 --port 8000 --workers 3`
   - UI: `streamlit run ui.py --server.port 8501 --server.enableCORS false`
5. Open **http://localhost:8501**, allow mic, record and send.

For **Nginx on port 80**, firewall, and **external access**, see **[WINDOWS_SETUP_GUIDE.md](WINDOWS_SETUP_GUIDE.md)**.

## Project Layout

| Item | Description |
|------|-------------|
| `requirements.txt` | Python dependencies (FastAPI, Whisper, Streamlit, etc.) |
| `backend.py` | FastAPI app: `/api/voice` (audio in → transcript + reply + TTS WAV) |
| `ui.py` | Streamlit app: mic capture, playback, calls backend |
| `config.py` | Settings from `.env` and paths |
| `nginx.conf` | Nginx reverse proxy: `/api` → backend, `/` → Streamlit |
| `scripts/download_models.py` | Downloads Whisper + Piper binary + Piper voice |
| `.env.example` | Example env vars (copy to `.env`) |
| **WINDOWS_SETUP_GUIDE.md** | Full step-by-step Windows setup, firewall, port forwarding, testing |

## Requirements

- Python 3.10+
- Gemini API key ([Google AI Studio](https://aistudio.google.com/apikey))
- ~2 GB disk for models

## License

Use and modify as needed for your project.
