"""Reusable Streamlit UI components and state helpers."""

from __future__ import annotations

import time
from typing import Iterator

import streamlit as st

from frontend.config import DEFAULT_MODEL, UISettings


def init_session_state() -> None:
    defaults = {
        "messages": [],
        "processed": False,
        "video_data": None,
        "token_usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar() -> UISettings:
    with st.sidebar:
        st.markdown(
            """
            <div class="app-brand">
              <div class="logo"></div>
              <div>
                <div class="title">VideoChat AI</div>
                <div style="color:#94a3b8;font-size:0.82rem;">Smart YouTube assistant</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()
        st.caption("Generation")
        temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.05)
        st.markdown("<div class='mini-note'>Model is auto-managed by backend.</div>", unsafe_allow_html=True)

        st.divider()
        usage = st.session_state["token_usage"]
        st.caption("Token Usage")
        st.markdown(f"<span class='token-pill'>Prompt: {usage['prompt_tokens']}</span>", unsafe_allow_html=True)
        st.markdown(
            f"<span class='token-pill'>Completion: {usage['completion_tokens']}</span>",
            unsafe_allow_html=True,
        )
        st.markdown(f"<span class='token-pill'>Total: {usage['total_tokens']}</span>", unsafe_allow_html=True)

        st.divider()
        st.markdown(
            "<div class='mini-note'>Tip: process a video first, then ask specific timestamp or topic questions.</div>",
            unsafe_allow_html=True,
        )

        if st.button("Clear Chat", width="stretch"):
            st.session_state["messages"] = []
            st.success("Chat history cleared.")

    return UISettings(api_key="", model=DEFAULT_MODEL, temperature=temperature)


def render_chat_history() -> None:
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def fake_stream_from_text(text: str, delay: float = 0.01) -> Iterator[str]:
    """Simple chunk streaming fallback to mimic live assistant typing."""
    words = text.split()
    acc = ""
    for word in words:
        acc += f"{word} "
        yield acc
        time.sleep(delay)
