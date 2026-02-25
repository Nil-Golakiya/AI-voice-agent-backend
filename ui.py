import os
import base64
import requests
import streamlit as st

# Direct backend (single worker): use port 8000. For load balancing via Nginx, set
# VOICE_AI_API_BASE=http://127.0.0.1 so requests go to Nginx (port 80), which forwards to 8000/8001/8002.
DEFAULT_API_BASE = "http://127.0.0.1:8000"
API_BASE = (os.getenv("VOICE_AI_API_BASE") or DEFAULT_API_BASE).rstrip("/")

def get_api_url(path: str) -> str:
    base = API_BASE if API_BASE else DEFAULT_API_BASE
    return f"{base}{path}"


st.set_page_config(page_title="Voice AI", page_icon="🎤", layout="wide")

st.markdown("""
<style>
    /* ── Hide sidebar completely ── */
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }

    /* ── Full-width centered layout ── */
    .main .block-container {
        max-width: 760px !important;
        margin: 0 auto !important;
        padding: 2rem 1.5rem !important;
    }

    /* ── INPUT ROW: flex, centered, tight gaps between icons ── */
    [data-testid="stHorizontalBlock"]:has([data-testid="stAudioInput"]) {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0.25rem !important;
        min-height: 2.5rem !important;
        width: 100% !important;
    }

    /* Each column in the input row */
    [data-testid="stHorizontalBlock"]:has([data-testid="stAudioInput"]) > div,
    [data-testid="stHorizontalBlock"]:has([data-testid="stAudioInput"]) [data-testid="column"] {
        height: 2.5rem !important;
        min-height: 2.5rem !important;
        max-height: 2.5rem !important;
        display: flex !important;
        align-items: center !important;
        padding: 0 !important;
        margin: 0 !important;
        flex-shrink: 0 !important;
    }
    [data-testid="stHorizontalBlock"]:has([data-testid="stAudioInput"]) > div > div,
    [data-testid="stHorizontalBlock"]:has([data-testid="stAudioInput"]) [data-testid="column"] > div {
        padding: 0 !important;
        margin: 0 !important;
        width: 100% !important;
        min-height: 0 !important;
        display: flex !important;
        align-items: center !important;
    }

    /* ── Text input — stretches to fill remaining space ── */
    [data-testid="stTextInput"] { width: 100% !important; }
    [data-testid="stTextInput"] input {
        height: 2.5rem !important;
        border-radius: 0.75rem !important;
    }

    /* ── Mic button ── */
    [data-testid="column"]:has([data-testid="stAudioInput"]) {
        min-width: 2.5rem !important;
        max-width: 2.5rem !important;
        flex: 0 0 2.5rem !important;
    }
    [data-testid="stAudioInput"] {
        width: 2.5rem !important; min-width: 2.5rem !important; max-width: 2.5rem !important;
        height: 2.5rem !important; margin: 0 !important; padding: 0 !important;
        display: flex !important; align-items: center !important;
    }
    [data-testid="stAudioInput"] > div {
        width: 2.5rem !important; min-width: 2.5rem !important; max-width: 2.5rem !important;
        height: 2.5rem !important; overflow: hidden !important;
        margin: 0 !important; padding: 0 !important;
        display: flex !important; align-items: center !important;
    }
    [data-testid="stAudioInput"] button {
        width: 2.5rem !important; min-width: 2.5rem !important; max-width: 2.5rem !important;
        height: 2.5rem !important; min-height: 2.5rem !important;
        padding: 0 !important; border-radius: 50% !important;
        cursor: pointer !important;
        display: flex !important; align-items: center !important; justify-content: center !important;
    }
    [data-testid="stAudioInput"] button > *:not(:first-child) { display: none !important; }
    [data-testid="stAudioInput"] > div > div:not(:has(button)) { display: none !important; }

    /* ── Audio checkbox ── */
    [data-testid="stCheckbox"] { margin: 0 !important; padding: 0 !important; }
    [data-testid="stCheckbox"] label {
        margin: 0 !important; padding: 0 !important;
        min-height: 2.5rem !important;
        display: flex !important; align-items: center !important;
        white-space: nowrap !important;
    }
    [data-testid="stCheckbox"] [data-testid="stTooltipIcon"],
    [data-testid="stCheckbox"] label div[role="button"] { display: none !important; }

    /* ── Red send button ── */
    [data-testid="stButton"] button[kind="primary"] {
        border-radius: 50% !important;
        width: 2.5rem !important; height: 2.5rem !important;
        min-height: 2.5rem !important; padding: 0 !important;
        flex-shrink: 0 !important;
    }

    /* ══════════════════════════════════════════════
       ＋ FILE UPLOADER  →  disguised as circle button
       ══════════════════════════════════════════════ */
    [data-testid="column"]:has([data-testid="stFileUploader"]) {
        flex: 0 0 2.5rem !important;
        min-width: 2.5rem !important;
        max-width: 2.5rem !important;
    }
    [data-testid="stFileUploader"] {
        width: 2.5rem !important; min-width: 2.5rem !important;
        max-width: 2.5rem !important;
        padding: 0 !important; margin: 0 !important;
    }
    [data-testid="stFileUploader"] section {
        padding: 0 !important; margin: 0 !important;
        border: none !important; background: transparent !important;
        min-height: unset !important; width: 2.5rem !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        padding: 0 !important; margin: 0 !important;
        border: none !important; background: transparent !important;
        box-shadow: none !important;
        width: 2.5rem !important; height: 2.5rem !important;
        display: flex !important; align-items: center !important; justify-content: center !important;
    }
    /* Hide drag-drop text / icon area */
    [data-testid="stFileUploaderDropzone"] > div:not(:has(input[type="file"])) {
        display: none !important;
    }
    [data-testid="stFileUploaderDropzone"] > div:has(input[type="file"]) {
        display: flex !important; align-items: center !important; justify-content: center !important;
        width: 2.5rem !important; height: 2.5rem !important;
        padding: 0 !important; margin: 0 !important;
    }
    /* The label = clickable circle */
    [data-testid="stFileUploaderDropzone"] label,
    [data-testid="stFileUploaderDropzone"] span[role="button"] {
        width: 2.5rem !important; height: 2.5rem !important;
        min-width: 2.5rem !important; min-height: 2.5rem !important;
        padding: 0 !important; margin: 0 !important;
        border-radius: 50% !important;
        border: 1.5px solid rgba(255,255,255,0.35) !important;
        background: transparent !important;
        color: transparent !important;
        font-size: 0 !important;
        display: flex !important; align-items: center !important; justify-content: center !important;
        cursor: pointer !important;
        transition: background 0.15s, border-color 0.15s !important;
    }
    [data-testid="stFileUploaderDropzone"] label:hover,
    [data-testid="stFileUploaderDropzone"] span[role="button"]:hover {
        background: rgba(255,255,255,0.1) !important;
        border-color: rgba(255,255,255,0.6) !important;
    }
    /* ＋ symbol injected via pseudo-element */
    [data-testid="stFileUploaderDropzone"] label::after,
    [data-testid="stFileUploaderDropzone"] span[role="button"]::after {
        content: "＋" !important;
        font-size: 1.25rem !important;
        line-height: 1 !important;
        color: white !important;
    }
    /* Hide uploaded-file listing so row stays clean */
    [data-testid="stFileUploader"] [data-testid="stFileUploaderFile"],
    [data-testid="stFileUploader"] [data-testid="stFileUploaderDeleteBtn"],
    [data-testid="stFileUploader"] small {
        display: none !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────────
if "messages"   not in st.session_state: st.session_state.messages   = []
if "_input_key" not in st.session_state: st.session_state._input_key = 0

# ── Title ──────────────────────────────────────────────────────────────────────
st.title("🎤 Local Voice AI")
st.caption("Text, voice, or file → reply with text + audio")

# ── Chat history ───────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["text"])
        if msg.get("audio_b64"):
            st.audio(base64.b64decode(msg["audio_b64"]), format="audio/wav")


with st.container():
    c_input, c_mic, c_plus, c_audio, c_arrow = st.columns(
        [6, 0.3, 0.03, 0.85, 0.2]
    )

    with c_input:
        user_input = st.text_input(
            "Message",
            placeholder="Ask anything",
            key=f"user_input_{st.session_state._input_key}",
            label_visibility="collapsed",
        )

    with c_mic:
        audio_input = st.audio_input(
            "Record",
            sample_rate=16000,
            label_visibility="collapsed",
            help="Click to record, then ↑ to send.",
        )

    with c_plus:
        uploaded = st.file_uploader(
            "Attach",
            type=["wav"],
            label_visibility="collapsed",
            key="upload",
            help="Attach a .wav audio file — click ＋",
        )

    with c_audio:
        generate_audio = st.checkbox(
            "Audio",
            value=True,
            key="generate_audio",
            help="Check for voice reply, uncheck for text only.",
        )

    with c_arrow:
        send_btn = st.button("↑", type="primary", key="send_btn")

st.caption('🎤 Record or type, then ↑ to send. ＋ to attach a .wav. "Audio" toggles voice reply.')

# Show attached filename
if uploaded is not None:
    st.caption(f"📎 **{uploaded.name}** attached — click ↑ to send.")

# ── Resolve audio bytes ────────────────────────────────────────────────────────
audio_bytes = None
if audio_input:
    audio_bytes = audio_input.read()
elif uploaded is not None:
    if not uploaded.name.lower().endswith(".wav"):
        st.error("Please select a .wav file.")
    else:
        audio_bytes = uploaded.read()

# ── Send logic ─────────────────────────────────────────────────────────────────
def do_send(text_content=None, use_audio=False, generate_audio=True):
    if use_audio and audio_bytes:
        api_url = get_api_url("/api/voice")
        with st.spinner("…"):
            try:
                r = requests.post(
                    api_url,
                    files={"audio": ("recording.wav", audio_bytes, "audio/wav")},
                    data={"generate_audio": "true" if generate_audio else "false"},
                )
                r.raise_for_status()
                data = r.json()
            except requests.exceptions.RequestException as e:
                st.error(f"API error: {e}")
                if getattr(e, "response", None) is not None:
                    try: st.code(e.response.text)
                    except Exception: pass
                st.stop()
        user_display = data.get("transcript", "") or "_No speech detected._"
        reply_text   = data.get("reply_text", "")
        audio_b64    = data.get("audio_base64") if generate_audio else None

    elif text_content and str(text_content).strip():
        api_url = get_api_url("/api/text")
        with st.spinner("…"):
            try:
                r = requests.post(
                    api_url,
                    json={"text": str(text_content).strip(), "generate_audio": generate_audio},
                )
                r.raise_for_status()
                data = r.json()
            except requests.exceptions.RequestException as e:
                st.error(f"API error: {e}")
                if getattr(e, "response", None) is not None:
                    try: st.code(e.response.text)
                    except Exception: pass
                st.stop()
        user_display = str(text_content).strip()
        reply_text   = data.get("reply_text", "")
        audio_b64    = data.get("audio_base64") if generate_audio else None

    else:
        return False

    st.session_state.messages.append({"role": "user",      "text": user_display, "audio_b64": None})
    st.session_state.messages.append({"role": "assistant", "text": reply_text,   "audio_b64": audio_b64})
    return True


text_content = (user_input or "").strip()

if send_btn:
    if audio_bytes:
        sent = do_send(use_audio=True, generate_audio=generate_audio)
    elif text_content:
        sent = do_send(text_content=text_content, use_audio=False, generate_audio=generate_audio)
    else:
        sent = False
        st.warning("Type a message or add voice (record/upload), then click ↑.")

    if sent:
        st.session_state._input_key = st.session_state.get("_input_key", 0) + 1
        st.rerun()

st.divider()
st.caption("Local CPU-only • Whisper + Gemini + Piper")