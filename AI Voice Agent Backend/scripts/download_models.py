# =============================================================================
# Model Download Script: Faster-Whisper + Piper (Windows / cross-platform)
# =============================================================================
# Run from project root: python scripts/download_models.py
# Creates models/whisper and models/piper, downloads:
#   - Faster-Whisper "base" model (or set WHISPER_MODEL=tiny for smaller/faster)
#   - Piper Windows binary + en_US-lessac-medium voice
# =============================================================================

import os
import shutil
import sys
import zipfile
from pathlib import Path

# Add project root to path so we can import config
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import config

# --- Faster-Whisper: download by loading the model ---
def download_whisper():
    """Download Faster-Whisper model (saved to config.WHISPER_MODELS_DIR)."""
    print("Downloading Faster-Whisper model:", config.WHISPER_MODEL)
    config.WHISPER_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    from faster_whisper import WhisperModel
    WhisperModel(
        config.WHISPER_MODEL,
        device="cpu",
        compute_type="int8",
        download_root=str(config.WHISPER_MODELS_DIR),
    )
    print("Faster-Whisper model ready.")


# --- Piper: download binary + voice from GitHub / Hugging Face ---
def download_file(url: str, dest: Path, desc: str = ""):
    """Download a file with progress (no extra deps; urllib)."""
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": "Voice-AI-Setup/1.0"})
        with urllib.request.urlopen(req) as resp:
            total = int(resp.headers.get("Content-Length", 0))
            data = resp.read()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"  Downloaded: {dest.name}" if desc else f"  {dest.name}")
        return True
    except Exception as e:
        print(f"  Error: {e}")
        return False


def download_piper_windows():
    """Download Piper Windows binary from GitHub releases."""
    # rhasspy/piper: Windows build is in release 2023.11.14-2 (v1.2.0 has no Windows asset)
    version = "2023.11.14-2"
    base_url = "https://github.com/rhasspy/piper/releases/download"
    zip_name = "piper_windows_amd64.zip"
    url = f"{base_url}/{version}/{zip_name}"
    dest_zip = config.PIPER_DIR / zip_name
    if (config.PIPER_DIR / "piper.exe").exists():
        print("Piper binary already present.")
        return True
    print("Downloading Piper Windows binary...")
    if not download_file(url, dest_zip, "Piper zip"):
        print("Manual: download from https://github.com/rhasspy/piper/releases and extract piper.exe to models/piper/")
        return False
    with zipfile.ZipFile(dest_zip) as z:
        z.extractall(config.PIPER_DIR)
    dest_zip.unlink()
    # Some zips put piper.exe in a subfolder (e.g. Piper-v1.2.0-windows-amd64/)
    for item in config.PIPER_DIR.iterdir():
        if item.is_dir():
            exe_in_sub = item / "piper.exe"
            if exe_in_sub.exists():
                for f in item.iterdir():
                    shutil.move(str(f), str(config.PIPER_DIR / f.name))
                item.rmdir()
                break
    print("Piper binary ready.")
    return True


def download_piper_voice():
    """Download a Piper voice (en_US-lessac-medium) from Hugging Face."""
    # Hugging Face: rhasspy/piper-voices, file en_US-lessac-medium.onnx + .onnx.json
    voice_dir = config.PIPER_DIR / "voices"
    voice_dir.mkdir(parents=True, exist_ok=True)
    base = "en_US-lessac-medium"
    base_url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium"
    onnx = voice_dir / f"{base}.onnx"
    json_file = voice_dir / f"{base}.onnx.json"
    if onnx.exists() and json_file.exists():
        print("Piper voice already present.")
        return True
    print("Downloading Piper voice (en_US-lessac-medium)...")
    ok1 = download_file(f"{base_url}/en_US-lessac-medium.onnx", onnx)
    ok2 = download_file(f"{base_url}/en_US-lessac-medium.onnx.json", json_file)
    if not (ok1 and ok2):
        print("Manual: get .onnx and .onnx.json from https://huggingface.co/rhasspy/piper-voices")
        return False
    print("Piper voice ready.")
    return True


def main():
    print("=== Voice AI Model Download ===\n")
    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)

    # Detect OS for Piper (optional: add Linux/Mac URLs later)
    import platform
    if platform.system() == "Windows":
        download_piper_windows()
        download_piper_voice()
    else:
        print("Piper: For non-Windows, download Piper from https://github.com/rhasspy/piper/releases and a voice from https://huggingface.co/rhasspy/piper-voices")
        print("Set PIPER_BIN_PATH and PIPER_VOICE_PATH in .env")

    download_whisper()
    print("\nDone. Set GEMINI_API_KEY in .env and run the backend + UI.")


if __name__ == "__main__":
    main()
