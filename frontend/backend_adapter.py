"""Adapter layer between Streamlit UI and your existing backend implementation.

Keep your core business logic in backend modules and wire it here.
"""

from __future__ import annotations

from datetime import timedelta
from dataclasses import dataclass
from typing import Iterator, Optional
from urllib.parse import parse_qs, urlparse

from groq import Groq
from youtube_transcript_api import YouTubeTranscriptApi


class BackendIntegrationError(RuntimeError):
    """Raised when the UI cannot call backend logic."""


@dataclass
class ProcessResult:
    video_id: str
    title: str
    summary: str
    transcript: str


@dataclass
class ChatResult:
    text: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class BackendAdapter:
    """Thin wrapper so frontend stays decoupled from backend implementation details."""

    def __init__(self) -> None:
        self._video_id: str = ""
        self._title: str = ""
        self._summary: str = ""
        self._transcript: str = ""

    @staticmethod
    def _extract_video_id(youtube_url: str) -> str:
        parsed = urlparse(youtube_url.strip())
        if "youtu.be" in parsed.netloc:
            return parsed.path.lstrip("/").split("/")[0]
        if "youtube.com" in parsed.netloc:
            query_map = parse_qs(parsed.query)
            if "v" in query_map and query_map["v"]:
                return query_map["v"][0]
        return ""

    @staticmethod
    def _format_ts(seconds: float) -> str:
        whole_seconds = int(seconds)
        return str(timedelta(seconds=whole_seconds))

    @staticmethod
    def _build_chat_client(api_key: str) -> Groq:
        if not api_key:
            raise BackendIntegrationError("Missing API key. Set GROQ_API_KEY in .env or Model Settings.")
        return Groq(api_key=api_key)

    @staticmethod
    def _fetch_transcript(video_id: str) -> str:
        if not video_id:
            raise BackendIntegrationError("Invalid YouTube URL: unable to extract video id.")

        preferred_languages = ["en", "en-US", "en-GB", "hi", "hi-IN"]
        transcript_items = None

        # Support both legacy and newer youtube-transcript-api interfaces.
        try:
            transcript_items = YouTubeTranscriptApi.get_transcript(video_id, languages=preferred_languages)
        except AttributeError:
            # Newer interface path.
            last_error: Exception | None = None
            api = YouTubeTranscriptApi()
            for lang in preferred_languages:
                try:
                    fetched = api.fetch(video_id, languages=[lang])
                    transcript_items = []
                    for item in fetched:
                        transcript_items.append(
                            {
                                "text": (
                                    getattr(item, "text", "")
                                    if not isinstance(item, dict)
                                    else item.get("text", "")
                                ),
                                "start": (
                                    getattr(item, "start", 0.0)
                                    if not isinstance(item, dict)
                                    else item.get("start", 0.0)
                                ),
                            }
                        )
                    if transcript_items:
                        break
                except Exception as exc:
                    last_error = exc

            if not transcript_items:
                raise BackendIntegrationError(
                    "Transcript unavailable in supported languages (en/hi). "
                    f"Details: {last_error}"
                )
        except Exception:
            # Legacy fallback path with explicit language trials.
            last_error = None
            for lang in preferred_languages:
                try:
                    transcript_items = YouTubeTranscriptApi.get_transcript(video_id, languages=[lang])
                    if transcript_items:
                        break
                except Exception as exc:
                    last_error = exc

            if not transcript_items:
                raise BackendIntegrationError(
                    "Transcript unavailable in supported languages (en/hi). "
                    f"Details: {last_error}"
                )

        if not transcript_items:
            raise BackendIntegrationError("Transcript not found for this video.")

        lines: list[str] = []
        for item in transcript_items:
            text = (item.get("text") or "").strip()
            if not text:
                continue
            ts = BackendAdapter._format_ts(float(item.get("start", 0)))
            lines.append(f"[{ts}] {text}")
        return "\n".join(lines)

    @staticmethod
    def _generate_summary(client: Groq, model: str, temperature: float, transcript: str) -> str:
        # Keep summary context bounded for reliability on longer transcripts.
        transcript_slice = transcript[:14000]
        completion = client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You summarize YouTube transcripts clearly and concisely. "
                        "Return a short paragraph and 4 bullet points."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Summarize this transcript:\n\n{transcript_slice}",
                },
            ],
        )
        return (completion.choices[0].message.content or "").strip()

    def process_video(
        self,
        youtube_url: str,
        api_key: str,
        model: str,
        temperature: float,
    ) -> ProcessResult:
        """Process the video and return data needed by the UI.

        Uses YouTube transcript + Groq summarization.
        """
        try:
            video_id = self._extract_video_id(youtube_url)
            if not video_id:
                raise BackendIntegrationError("Invalid YouTube URL.")

            transcript = self._fetch_transcript(video_id)
            client = self._build_chat_client(api_key)
            summary = self._generate_summary(client, model, temperature, transcript)

            self._video_id = video_id
            self._title = f"YouTube Video ({video_id})"
            self._summary = summary
            self._transcript = transcript

            return ProcessResult(
                video_id=video_id,
                title=self._title,
                summary=summary,
                transcript=transcript,
            )
        except Exception as exc:
            if isinstance(exc, NotImplementedError):
                raise
            if isinstance(exc, BackendIntegrationError):
                raise
            raise BackendIntegrationError(f"Video processing failed: {exc}") from exc

    def chat(
        self,
        user_message: str,
        api_key: str,
        model: str,
        temperature: float,
        transcript: str,
        chat_history: list[dict],
    ) -> ChatResult:
        """Return a single assistant reply.

        Uses transcript-grounded Q&A over Groq chat completion.
        """
        try:
            client = self._build_chat_client(api_key)
            transcript_context = (transcript or self._transcript or "")[:18000]
            if not transcript_context:
                raise BackendIntegrationError("No transcript context found. Process a video first.")

            history_window = chat_history[-8:] if chat_history else []
            history_text = "\n".join(
                [f"{m.get('role', 'user')}: {m.get('content', '')}" for m in history_window]
            )

            completion = client.chat.completions.create(
                model=model,
                temperature=temperature,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful assistant that answers strictly from the provided YouTube transcript. "
                            "If information is missing, say so clearly. Prefer concise, accurate answers."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Transcript:\n{transcript_context}\n\n"
                            f"Conversation so far:\n{history_text}\n\n"
                            f"User question: {user_message}"
                        ),
                    },
                ],
            )

            usage = completion.usage
            return ChatResult(
                text=(completion.choices[0].message.content or "").strip(),
                prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
                completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
            )
        except Exception as exc:
            if isinstance(exc, NotImplementedError):
                raise
            if isinstance(exc, BackendIntegrationError):
                raise
            raise BackendIntegrationError(f"Chat failed: {exc}") from exc

    def chat_stream(
        self,
        user_message: str,
        api_key: str,
        model: str,
        temperature: float,
        transcript: str,
        chat_history: list[dict],
    ) -> Optional[Iterator[str]]:
        """Optional streaming generator. Return None if backend has no streaming support."""
        return None
