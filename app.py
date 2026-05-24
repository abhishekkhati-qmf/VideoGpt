from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass
from typing import Iterator
from urllib.parse import parse_qs, urlparse

import streamlit as st
from dotenv import load_dotenv

from frontend.backend_adapter import BackendAdapter, BackendIntegrationError


APP_NAME = "VideoGPT"
APP_TAGLINE = "Chat with any YouTube video intelligently."
APP_ICON = "✨"
DEFAULT_MODEL = "llama-3.3-70b-versatile"
DEFAULT_TEMPERATURE = 0.25
YOUTUBE_URL_REGEX = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[A-Za-z0-9_-]{11}.*$",
    re.IGNORECASE,
)

load_dotenv()

ENV_API_KEY = (
  os.getenv("VIDEOGPT_API_KEY")
  or os.getenv("GROQ_API_KEY")
  or os.getenv("OPENAI_API_KEY")
  or ""
)
ENV_MODEL = os.getenv("VIDEOGPT_MODEL") or DEFAULT_MODEL
try:
  ENV_TEMPERATURE = float(os.getenv("VIDEOGPT_TEMPERATURE", str(DEFAULT_TEMPERATURE)))
except ValueError:
  ENV_TEMPERATURE = DEFAULT_TEMPERATURE


APP_CSS = """
<style>
:root {
  --bg: #f7f8fc;
  --card: rgba(255, 255, 255, 0.78);
  --card-strong: #ffffff;
  --text: #1f2937;
  --muted: #6b7280;
  --line: rgba(125, 141, 184, 0.25);
  --shadow: 0 14px 38px rgba(78, 95, 135, 0.14);
  --shadow-soft: 0 8px 22px rgba(122, 136, 174, 0.12);
  --accent-a: #8b9dff;
  --accent-b: #a287ff;
  --accent-c: #6cc5ff;
}

html, body, [class*="css"] {
  font-family: "Outfit", "Plus Jakarta Sans", "Segoe UI", sans-serif;
  color: var(--text);
}

.stApp {
  background:
    radial-gradient(circle at 10% 0%, rgba(162, 135, 255, 0.18), transparent 33%),
    radial-gradient(circle at 90% 3%, rgba(108, 197, 255, 0.2), transparent 28%),
    linear-gradient(180deg, #fbfcff 0%, #f6f7fb 100%);
}

[data-testid="stSidebar"] {
  display: none !important;
}

.block-container {
  max-width: 900px;
  padding-top: 1.2rem;
  padding-bottom: 2.2rem;
}

.hero {
  border: 1px solid rgba(157, 169, 205, 0.26);
  border-radius: 30px;
  background: linear-gradient(165deg, rgba(255, 255, 255, 0.88), rgba(248, 250, 255, 0.82));
  box-shadow: var(--shadow);
  position: relative;
  overflow: hidden;
  text-align: center;
  padding: 2.35rem 1.4rem 1.8rem;
  margin-bottom: 1rem;
}

.hero:before,
.hero:after {
  content: "";
  position: absolute;
  border-radius: 999px;
  filter: blur(6px);
}

.hero:before {
  width: 240px;
  height: 240px;
  left: -120px;
  top: -120px;
  background: radial-gradient(circle, rgba(162, 135, 255, 0.3), transparent 70%);
}

.hero:after {
  width: 260px;
  height: 260px;
  right: -120px;
  top: -120px;
  background: radial-gradient(circle, rgba(108, 197, 255, 0.28), transparent 70%);
}

.logo-chip {
  width: 58px;
  height: 58px;
  margin: 0 auto 0.7rem;
  border-radius: 18px;
  background: linear-gradient(140deg, var(--accent-a), var(--accent-b) 50%, var(--accent-c));
  box-shadow: 0 12px 32px rgba(139, 157, 255, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.35rem;
  animation: floaty 3s ease-in-out infinite;
}

.hero h1 {
  margin: 0;
  letter-spacing: -0.03em;
  font-size: clamp(2.2rem, 8vw, 3.65rem);
  line-height: 1.03;
  font-weight: 800;
  background: linear-gradient(110deg, #6274f9, #9f6eff 45%, #5caeff 95%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero p {
  margin: 0.55rem auto 0;
  max-width: 640px;
  color: var(--muted);
  font-size: 1rem;
}

.soft-divider {
  height: 1px;
  margin: 1rem 0 0;
  background: linear-gradient(90deg, transparent, rgba(154, 167, 208, 0.66), transparent);
}

.floating-card {
  border: 1px solid var(--line);
  border-radius: 22px;
  background: var(--card);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  box-shadow: var(--shadow-soft);
  padding: 1rem;
  margin-bottom: 0.95rem;
  transition: transform 0.24s ease, box-shadow 0.24s ease;
}

.floating-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 28px rgba(94, 113, 158, 0.18);
}

.section-title {
  margin-bottom: 0.6rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.stTextInput > div > div > input,
.stSelectbox > div > div,
.stTextArea textarea {
  border: 1px solid rgba(149, 165, 208, 0.45) !important;
  border-radius: 14px !important;
  background: #ffffff !important;
  color: #1f2937 !important;
}

.stButton button {
  border-radius: 14px !important;
  border: 1px solid rgba(118, 130, 233, 0.35) !important;
  background: linear-gradient(120deg, #6b7dfb, #8b6ff8 50%, #5ab8ff) !important;
  color: #ffffff !important;
  font-weight: 700 !important;
  min-height: 42px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  box-shadow: 0 10px 26px rgba(110, 127, 246, 0.3);
}

.stButton button:hover {
  transform: translateY(-2px);
  box-shadow: 0 14px 30px rgba(110, 127, 246, 0.36);
}

.primary-glow button {
  animation: pulse 2.2s ease-in-out infinite;
}

.thumb-wrap {
  border-radius: 16px;
  overflow: hidden;
  border: 1px solid rgba(144, 161, 201, 0.38);
}

.pill-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin: 0.2rem 0 0.2rem;
}

.pill {
  border-radius: 999px;
  border: 1px solid rgba(138, 154, 201, 0.38);
  padding: 0.24rem 0.6rem;
  font-size: 0.76rem;
  color: #51607f;
  background: rgba(255, 255, 255, 0.74);
}

[data-testid="stChatMessage"] {
  border: 1px solid rgba(140, 159, 210, 0.3);
  border-radius: 16px;
  background: #ffffff;
  box-shadow: 0 6px 16px rgba(132, 146, 182, 0.12);
  animation: rise 0.2s ease-out;
}

[data-testid="stChatInput"] {
  position: sticky;
  bottom: 0;
  z-index: 5;
  background: linear-gradient(180deg, rgba(246, 247, 252, 0), rgba(246, 247, 252, 0.95) 36%);
  padding-top: 0.5rem;
}

.empty {
  border: 1px dashed rgba(149, 165, 208, 0.55);
  border-radius: 18px;
  padding: 1rem;
  text-align: center;
  color: #7b879e;
  background: linear-gradient(180deg, #ffffff, #fafbff);
}

.small-note {
  color: #7f8aa3;
  font-size: 0.82rem;
}

@keyframes rise {
  from { transform: translateY(4px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

@keyframes pulse {
  0% { box-shadow: 0 10px 26px rgba(110, 127, 246, 0.22); }
  100% { box-shadow: 0 14px 36px rgba(110, 127, 246, 0.36); }
}

@keyframes floaty {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-5px); }
}

@media (max-width: 768px) {
  .block-container {
    padding-top: 0.7rem;
    padding-left: 0.6rem;
    padding-right: 0.6rem;
  }

  .hero {
    padding: 1.65rem 0.9rem 1.2rem;
    border-radius: 22px;
  }

  .floating-card {
    border-radius: 16px;
    padding: 0.8rem;
  }
}
</style>
"""


@dataclass
class AppSettings:
    api_key: str
    model: str
    temperature: float


def init_state() -> None:
    defaults = {
        "messages": [],
        "processed": False,
        "video_data": None,
        "token_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_valid_youtube_url(url: str) -> bool:
    return bool(url and YOUTUBE_URL_REGEX.match(url.strip()))


def extract_video_id(url: str) -> str | None:
    if not is_valid_youtube_url(url):
        return None

    parsed = urlparse(url.strip())
    if "youtu.be" in parsed.netloc:
        return parsed.path.lstrip("/").split("/")[0] or None

    if "youtube.com" in parsed.netloc:
        query_map = parse_qs(parsed.query)
        if "v" in query_map and query_map["v"]:
            return query_map["v"][0]

    return None


def thumbnail_url(video_id: str | None) -> str | None:
    if not video_id:
        return None
    return f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"


def derive_key_points(summary: str) -> list[str]:
    if not summary:
        return []
    lines = re.split(r"(?<=[.!?])\s+", summary.strip())
    points: list[str] = []
    for line in lines:
        candidate = line.strip().strip("-")
        if candidate:
            points.append(candidate)
        if len(points) == 5:
            break
    return points


def extract_timestamp_highlights(transcript: str) -> list[str]:
    if not transcript:
        return []
    matches = re.findall(r"\b(?:\d{1,2}:)?\d{1,2}:\d{2}\b.{0,110}", transcript)
    return [item.strip() for item in matches[:6]]


def stream_text(text: str, delay: float = 0.012) -> Iterator[str]:
    words = text.split()
    acc = ""
    for word in words:
        acc += f"{word} "
        yield acc
        time.sleep(delay)


def get_settings() -> AppSettings:
    # Runtime settings are sourced from .env only (no UI controls).
    return AppSettings(
        api_key=ENV_API_KEY,
        model=ENV_MODEL if ENV_MODEL else DEFAULT_MODEL,
        temperature=max(0.0, min(1.0, ENV_TEMPERATURE)),
    )


def render_hero() -> None:
    st.markdown(
        f"""
        <section class="hero">
          <div class="logo-chip">{APP_ICON}</div>
          <h1>{APP_NAME}</h1>
          <p>{APP_TAGLINE}</p>
          <div class="soft-divider"></div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_input_section(settings: AppSettings, backend: BackendAdapter) -> None:
    st.markdown("<section class='floating-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>YouTube Input</div>", unsafe_allow_html=True)

    col_url, col_btn = st.columns([4.5, 1.2], vertical_alignment="bottom")
    with col_url:
        url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
    with col_btn:
        st.markdown("<div class='primary-glow'>", unsafe_allow_html=True)
        process_clicked = st.button("Process Video", width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    if url and not is_valid_youtube_url(url):
        st.error("Please enter a valid YouTube URL.")

    vid = extract_video_id(url) if url else None
    thumb = thumbnail_url(vid)
    if thumb:
        st.markdown("<div class='thumb-wrap'>", unsafe_allow_html=True)
        st.image(thumb, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    if process_clicked:
        if not url or not is_valid_youtube_url(url):
            st.error("A valid YouTube URL is required.")
        elif not settings.api_key:
          st.error("Missing API key. Set GROQ_API_KEY in .env.")
        else:
            with st.status("Processing video", expanded=True) as status:
                st.write("Fetching transcript and metadata...")
                st.write("Creating AI context for chat...")
                try:
                    result = backend.process_video(
                        youtube_url=url,
                        api_key=settings.api_key,
                        model=settings.model,
                        temperature=settings.temperature,
                    )
                    st.session_state["video_data"] = result
                    st.session_state["processed"] = True
                    status.update(label="Video processed", state="complete")
                    st.success("Video processed successfully. You can now chat below.")
                except NotImplementedError:
                    status.update(label="Backend integration pending", state="error")
                    st.warning("Connect your backend in frontend/backend_adapter.py.")
                except BackendIntegrationError as exc:
                    status.update(label="Processing failed", state="error")
                    st.error(str(exc))

    st.markdown("</section>", unsafe_allow_html=True)


def render_insights_section() -> None:
    st.markdown("<section class='floating-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Video Insights</div>", unsafe_allow_html=True)

    data = st.session_state.get("video_data")
    if not data:
        st.markdown(
            """
            <div class="empty">
              <div style="font-size:1.5rem;">🧾</div>
              <div style="font-weight:700;margin-top:0.3rem;">Insights will appear here</div>
              <div style="margin-top:0.2rem;">Process a video to generate summary, key points, and transcript highlights.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("</section>", unsafe_allow_html=True)
        return

    st.markdown(f"### {data.title or 'YouTube Video'}")

    col_summary, col_highlights = st.columns(2)
    with col_summary:
        st.markdown("#### Summary")
        st.write(data.summary or "No summary available.")

        st.markdown("#### Key Points")
        for point in derive_key_points(data.summary):
            st.markdown(f"- {point}")

    with col_highlights:
        st.markdown("#### Timestamp Highlights")
        highlights = extract_timestamp_highlights(data.transcript)
        if highlights:
            for item in highlights:
                st.markdown(f"- {item}")
        else:
            st.caption("No timestamps found in transcript.")

    with st.expander("Open Full Transcript", expanded=False):
        st.write(data.transcript or "No transcript available.")

    st.markdown("</section>", unsafe_allow_html=True)


def render_chat_section(settings: AppSettings, backend: BackendAdapter) -> None:
    st.markdown("<section class='floating-card'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>Chat with Video</div>", unsafe_allow_html=True)

    usage = st.session_state["token_usage"]
    st.markdown(
        (
            "<div class='pill-row'>"
            f"<span class='pill'>Prompt: {usage['prompt_tokens']}</span>"
            f"<span class='pill'>Completion: {usage['completion_tokens']}</span>"
            f"<span class='pill'>Total: {usage['total_tokens']}</span>"
            "</div>"
        ),
        unsafe_allow_html=True,
    )

    if not st.session_state["messages"]:
        st.markdown(
            """
            <div class="empty" style="margin-bottom:0.7rem;">
              <div style="font-size:1.4rem;">💬</div>
              <div style="font-weight:700;margin-top:0.3rem;">Start the conversation</div>
              <div style="margin-top:0.2rem;">Ask questions about concepts, timestamps, examples, or summary details from the video.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    for message in st.session_state["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask anything about this video...", disabled=not st.session_state["processed"])

    if prompt:
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        transcript = ""
        data = st.session_state.get("video_data")
        if data:
            transcript = data.transcript

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    stream = backend.chat_stream(
                        user_message=prompt,
                        api_key=settings.api_key,
                        model=settings.model,
                        temperature=settings.temperature,
                        transcript=transcript,
                        chat_history=st.session_state["messages"],
                    )

                    placeholder = st.empty()
                    answer = ""

                    if stream:
                        for chunk in stream:
                            answer += chunk
                            placeholder.markdown(answer)
                    else:
                        chat_result = backend.chat(
                            user_message=prompt,
                            api_key=settings.api_key,
                            model=settings.model,
                            temperature=settings.temperature,
                            transcript=transcript,
                            chat_history=st.session_state["messages"],
                        )
                        for partial in stream_text(chat_result.text):
                            placeholder.markdown(partial)
                        answer = chat_result.text

                        usage["prompt_tokens"] += chat_result.prompt_tokens
                        usage["completion_tokens"] += chat_result.completion_tokens
                        usage["total_tokens"] = usage["prompt_tokens"] + usage["completion_tokens"]

                    st.session_state["messages"].append({"role": "assistant", "content": answer})
                except NotImplementedError:
                    st.warning("Backend integration is pending. Wire your logic in frontend/backend_adapter.py.")
                except BackendIntegrationError as exc:
                    st.error(str(exc))

    st.markdown("</section>", unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(page_title=APP_NAME, page_icon=APP_ICON, layout="centered")
    st.markdown(APP_CSS, unsafe_allow_html=True)

    init_state()
    settings = get_settings()
    backend = BackendAdapter()

    render_hero()
    render_input_section(settings, backend)
    render_chat_section(settings, backend)
    render_insights_section()


if __name__ == "__main__":
    main()
