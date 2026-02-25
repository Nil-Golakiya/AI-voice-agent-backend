# Local CPU-Only Voice AI — Full Windows Setup Guide

This guide walks you through setting up a **browser-accessible voice AI** on Windows 10/11: microphone → Whisper (STT) → Gemini API → Piper (TTS) → audio playback. No GPU, no containers.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Python Environment](#2-python-environment)
3. [Model Downloads](#3-model-downloads)
4. [Configuration (.env)](#4-configuration-env)
5. [Run Backend and UI (without Nginx)](#5-run-backend-and-ui-without-nginx)
6. [Nginx Reverse Proxy (port 80)](#6-nginx-reverse-proxy-port-80)
7. [Windows Firewall (port 80)](#7-windows-firewall-port-80)
8. [Router Port Forwarding (external access)](#8-router-port-forwarding-external-access)
9. [Testing](#9-testing)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Prerequisites

- **Windows 10 or 11** (64-bit).
- **Python 3.10 or 3.11** (3.12 may work; avoid 3.13 until dependencies confirm support).
- **~2 GB free disk** for models (Whisper base + Piper binary + one voice).
- **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey).

---

## 2. Python Environment

### 2.1 Install Python

1. Download the **Windows installer** from [python.org](https://www.python.org/downloads/).
2. Run the installer.
3. **Check “Add Python to PATH”** at the bottom.
4. Choose **“Customize installation”** and ensure **pip** and **py launcher** are selected.
5. Finish installation.

Verify in **PowerShell** or **Command Prompt**:

```powershell
python --version
# Should show e.g. Python 3.10.x or 3.11.x
```

### 2.2 Create project folder and virtual environment

```powershell
cd "C:\Nil AI ML\Presonal R&D\Presonal Project\voice-ai-system"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If you get an execution policy error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again: `.\.venv\Scripts\Activate.ps1`

### 2.3 Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

This installs FastAPI, Uvicorn, Streamlit, OpenAI Whisper, httpx, soundfile, pydub, python-dotenv, etc.

---

## 3. Model Downloads

### 3.1 Whisper (Speech-to-Text)

Whisper is downloaded automatically when you run the download script or the backend for the first time. The script below pre-downloads it so the first API call is fast.

### 3.2 Piper (Text-to-Speech)

Piper runs as a **Windows executable** plus a **voice model** (.onnx + .onnx.json). The script downloads both.

### 3.3 Run the download script

From the project root with the venv activated:

```powershell
python scripts/download_models.py
```

This will:

- **Whisper:** Download the model set in `.env` (default `base`) into `models/whisper/`. For a faster, lighter option use `tiny` (set `WHISPER_MODEL=tiny` in `.env` before running).
- **Piper (Windows):** Download the Piper Windows binary from GitHub into `models/piper/` and extract `piper.exe`.
- **Piper voice:** Download `en_US-lessac-medium` from Hugging Face into `models/piper/voices/`.

If the Piper voice download fails (e.g. redirect or rate limit), download manually:

1. [Piper releases](https://github.com/rhasspy/piper/releases) — get `Piper-v1.2.0-windows-amd64.zip`, extract `piper.exe` to `models/piper/`.
2. [Piper voices](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) — download `en_US-lessac-medium.onnx` and `en_US-lessac-medium.onnx.json` into `models/piper/voices/`.

### 3.4 Optional: Use a different Whisper model

In `.env` (see next section):

- `WHISPER_MODEL=tiny` — fastest, least accurate.
- `WHISPER_MODEL=base` — good balance (default).
- `WHISPER_MODEL=small` — better accuracy, slower on CPU.

---

## 4. Configuration (.env)

In the project root (`voice-ai-system`), create a file named `.env`:

```env
# Required: get from https://aistudio.google.com/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Whisper model size (tiny, base, small, medium, large)
WHISPER_MODEL=base

# Optional: paths (defaults point to models/piper and models/piper/voices/...)
# PIPER_BIN_PATH=C:\path\to\piper.exe
# PIPER_VOICE_PATH=C:\path\to\voices\en_US-lessac-medium.onnx

# Optional: Gemini model
# GEMINI_MODEL=gemini-1.5-flash
```

Replace `your_gemini_api_key_here` with your real key. Other variables can be left at defaults if you used the download script.

---

## 5. Run Backend and UI (without Nginx)

Use this to verify everything works before adding Nginx.

### 5.1 Terminal 1 — FastAPI backend

On **Windows**, use a single worker (multiple workers cause WinError 10022 with socket handling):

```powershell
cd "C:\Nil AI ML\Presonal R&D\Presonal Project\voice-ai-system"
.\.venv\Scripts\Activate.ps1
uvicorn backend:app --host 0.0.0.0 --port 8000
```

On Linux you can use `--workers 3` for more concurrency.

### 5.2 Terminal 2 — Streamlit UI

```powershell
cd "C:\Nil AI ML\Presonal R&D\Presonal Project\voice-ai-system"
.\.venv\Scripts\Activate.ps1
streamlit run ui.py --server.port 8501 --server.enableCORS false
```

### 5.3 Test in browser

- **UI:** [http://localhost:8501](http://localhost:8501)
- **API:** [http://localhost:8000/api/health](http://localhost:8000/api/health)

In the Streamlit sidebar, set **API base URL** to `http://localhost:8000` so the UI talks to the backend. Allow microphone when prompted, record, and click “Send to Voice AI”.

---

## 6. Nginx Reverse Proxy (port 80)

Nginx will listen on **port 80** and forward:

- `/api/*` → FastAPI (port 8000)
- Everything else → Streamlit (port 8501)

### 6.1 Install Nginx on Windows

1. Download the **mainline** Windows zip from [nginx.org](https://nginx.org/en/download.html) (e.g. `nginx-1.24.x.zip`).
2. Extract to a folder, e.g. `C:\nginx`.
3. No installer; you run `nginx.exe` from that folder.

### 6.2 Use the project’s Nginx config

1. Open `C:\nginx\conf\nginx.conf` in a text editor.
2. Replace its entire content with the content of this project’s `nginx.conf` (in the `voice-ai-system` folder).
3. In that config, the `upstream` blocks point to:
   - `127.0.0.1:8000`, `127.0.0.1:8001`, `127.0.0.1:8002` (FastAPI — load balanced)
   - `127.0.0.1:8501` (Streamlit)

4. **So the UI uses load balancing:** In your `.env` (or in the environment when starting Streamlit), set:
   ```env
   VOICE_AI_API_BASE=http://127.0.0.1
   ```
   Then the Streamlit app will send API requests to Nginx (port 80), and Nginx will distribute them across the three backend workers. If you leave this unset, the UI talks only to port 8000 (single worker).

So with backend workers and Streamlit running as in section 5, and `VOICE_AI_API_BASE=http://127.0.0.1` set, Nginx will proxy and load-balance correctly.

### 6.3 Start Nginx

```powershell
cd C:\nginx
.\nginx.exe
```

To reload after config changes:

```powershell
.\nginx.exe -s reload
```

To stop:

```powershell
.\nginx.exe -s stop
```

### 6.4 Test with Nginx

1. Start **backend** (uvicorn) and **Streamlit** as in section 5.
2. Start **Nginx** as above.
3. Open [http://localhost](http://localhost) in the browser. You should see the Streamlit UI. The app will call the API at `/api/voice` on the same host (no need to set “API base URL” in the sidebar).

---

## 7. Windows Firewall (port 80)

Allow inbound TCP 80 so Nginx can serve requests (needed for access from other devices on the LAN or from the internet if you later use port forwarding).

### 7.1 Add a firewall rule (Run as Administrator)

**PowerShell (Admin):**

```powershell
New-NetFirewallRule -DisplayName "Voice AI HTTP" -Direction Inbound -Protocol TCP -LocalPort 80 -Action Allow
```

**Or via GUI:**

1. **Windows Defender Firewall** → **Advanced settings**.
2. **Inbound Rules** → **New Rule**.
3. **Port** → **TCP** → **Specific local ports:** `80`.
4. **Allow the connection** → next → apply to Domain, Private, Public (as you need).
5. Name e.g. “Voice AI HTTP”.

---

## 8. Router Port Forwarding (external access)

To reach the app from the **internet** (e.g. from your phone or another network):

1. Log in to your router’s admin page (e.g. 192.168.1.1).
2. Find **Port Forwarding** / **Virtual Server** / **NAT**.
3. Add a rule:
   - **External port:** 80 (or e.g. 8080 if your ISP blocks 80).
   - **Internal IP:** Your PC’s LAN IP (e.g. 192.168.1.100). Find it with `ipconfig` (IPv4 Address).
   - **Internal port:** 80.
   - **Protocol:** TCP.
4. Save.

Then from another network, open `http://YOUR_PUBLIC_IP` (or `http://YOUR_PUBLIC_IP:8080` if you used 8080). Your **public IP** is shown on sites like [whatismyip.com](https://www.whatismyip.com/) or in the router’s status page.

**Security note:** This exposes the app to the internet. Use only on a trusted network or add authentication (e.g. reverse proxy auth, or VPN) if needed.

---

## 9. Testing

### 9.1 Local (same PC)

1. Open [http://localhost](http://localhost) (with Nginx) or [http://localhost:8501](http://localhost:8501) (Streamlit only).
2. Allow microphone access.
3. Record a short question and click “Send to Voice AI”.
4. You should see transcript, Gemini reply, and hear TTS audio.

### 9.2 Same network (e.g. phone / tablet)

1. On the Windows PC, run backend, Streamlit, and Nginx; firewall allows port 80.
2. Find the PC’s LAN IP: `ipconfig` → IPv4 Address (e.g. 192.168.1.100).
3. On the other device, open **http://192.168.1.100** in the browser.
4. Test mic and playback. **Note:** On some browsers, **microphone and autoplay** may require **HTTPS**. If mic or playback fails, see [Troubleshooting](#10-troubleshooting).

### 9.3 External (different network)

1. Configure port forwarding as in section 8.
2. Open `http://YOUR_PUBLIC_IP` (or with port if you used 8080).
3. Same flow: allow mic, record, send. HTTPS is often required for mic on mobile; see Troubleshooting.

---

## 10. Troubleshooting

### “Piper binary not found”

- Run `python scripts/download_models.py` and ensure `models/piper/piper.exe` exists.
- Or set `PIPER_BIN_PATH` in `.env` to the full path of `piper.exe`.

### “Piper voice not found”

- Ensure `models/piper/voices/en_US-lessac-medium.onnx` and `.onnx.json` exist. Re-run the download script or download them manually from [piper-voices](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium).
- Or set `PIPER_VOICE_PATH` in `.env` to the full path of the `.onnx` file.

### “Gemini API key not set”

- Create `.env` in the project root and set `GEMINI_API_KEY=your_key`.

### Microphone or playback not working in browser (especially on phone/external)

- Many browsers require **HTTPS** for `getUserMedia` (microphone) and sometimes for autoplay. On **localhost**, HTTP is usually allowed.
- For LAN or external access, consider:
  - **Option A:** Use a self-signed certificate and HTTPS in Nginx (search “nginx SSL self-signed Windows”).
  - **Option B:** Use a tunnel (e.g. ngrok, Cloudflare Tunnel) that provides HTTPS.

### Whisper first request very slow

- The first call loads the model into RAM; later calls are faster. Pre-download with `python scripts/download_models.py` so at least the model file is already on disk.

### Nginx “502 Bad Gateway”

- Ensure both the FastAPI app (port 8000) and Streamlit (port 8501) are running before opening the site.
- Check that `nginx.conf` has `server 127.0.0.1:8000` and `server 127.0.0.1:8501` in the upstream blocks.

### Port 80 already in use

- Another app (e.g. IIS, Skype, another web server) may be using port 80. Stop it or change Nginx to listen on another port (e.g. 8080) and adjust firewall/port forwarding accordingly.

---

## Quick reference

| Item              | Default / Command |
|-------------------|-------------------|
| Backend           | `uvicorn backend:app --host 0.0.0.0 --port 8000` (Windows: 1 worker; Linux: add `--workers 3`) |
| Streamlit         | `streamlit run ui.py --server.port 8501 --server.enableCORS false` (add `--server.address 0.0.0.0` for LAN/external access) |
| Nginx             | `C:\nginx\nginx.exe` (config: project’s `nginx.conf`) |
| Firewall          | Allow TCP 80 inbound |
| Port forwarding   | External 80 → PC LAN IP, port 80 |
| .env              | `GEMINI_API_KEY` required; optional `WHISPER_MODEL`, `PIPER_*` paths |

---

You now have a **local, CPU-only, browser-accessible voice AI** with Whisper STT, Gemini, and Piper TTS, optional Nginx on port 80, and steps for firewall and external access.
