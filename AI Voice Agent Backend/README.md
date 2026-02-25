# Voice AI Backend API

FastAPI backend for the Voice AI application providing Speech-to-Text, LLM processing, and Text-to-Speech capabilities.

## Features

- **Speech-to-Text**: Faster-Whisper (CPU-optimized)
- **LLM Processing**: Google Gemini API
- **Text-to-Speech**: Piper TTS (local)
- **API Endpoints**: RESTful FastAPI with automatic docs

## API Endpoints

- `GET /api/health` - Health check
- `POST /api/text` - Text-only pipeline (text → Gemini → optional TTS)
- `POST /api/voice` - Full pipeline (audio → STT → Gemini → optional TTS)

## Quick Start

### 1. Environment Setup

Create a `.env` file:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
```

### 2. Install Dependencies

```bash
pip install -r backend_requirements.txt
```

### 3. Download Models

```bash
python scripts/download_models.py
```

### 4. Run the Server

```bash
# Development
python main.py

# Production
uvicorn backend:app --host 0.0.0.0 --port 8000
```

## Deployment

### Railway

1. Create new Railway project
2. Connect this repository
3. Set environment variables in Railway dashboard
4. Deploy automatically

### Render

1. Create new Web Service
2. Connect this repository
3. Set build command: `pip install -r backend_requirements.txt`
4. Set start command: `uvicorn backend:app --host 0.0.0.0 --port $PORT`
5. Set environment variables

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key (required) | - |
| `GEMINI_MODEL` | Gemini model to use | `gemini-2.5-flash` |
| `WHISPER_MODEL` | Whisper model size | `base` |
| `BACKEND_HOST` | Server host | `0.0.0.0` |
| `BACKEND_PORT` | Server port | `8000` |
| `CORS_ORIGINS` | Allowed CORS origins | `*` |

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Model Storage

Models are stored in the `models/` directory:
- `models/whisper/` - Faster-Whisper models
- `models/piper/` - Piper TTS binary and voices

## Development

```bash
# Install development dependencies
pip install -r backend_requirements.txt

# Run with auto-reload
python main.py

# Run tests (if available)
pytest
```

## Production Notes

- Models are downloaded on first use
- CPU-only inference (no GPU required)
- Supports concurrent requests via FastAPI async
- CORS configured for cross-origin requests