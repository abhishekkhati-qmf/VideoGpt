"""Configuration constants and small helpers used across the frontend."""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlparse

APP_TITLE = "VideoChat AI"
APP_ICON = "🎬"
DEFAULT_MODEL = "gpt-4o-mini"

YOUTUBE_URL_REGEX = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[A-Za-z0-9_-]{11}.*$",
    re.IGNORECASE,
)


@dataclass
class UISettings:
    api_key: str = ""
    model: str = DEFAULT_MODEL
    temperature: float = 0.2


def is_valid_youtube_url(url: str) -> bool:
    if not url:
        return False
    return bool(YOUTUBE_URL_REGEX.match(url.strip()))


def extract_video_id(url: str) -> str | None:
    """Extract a YouTube video id from youtu.be or youtube.com URLs."""
    if not is_valid_youtube_url(url):
        return None

    parsed = urlparse(url.strip())
    if "youtu.be" in parsed.netloc:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid or None

    if "youtube.com" in parsed.netloc:
        query_map = parse_qs(parsed.query)
        if "v" in query_map and query_map["v"]:
            return query_map["v"][0]

    return None


def thumbnail_url(video_id: str | None) -> str | None:
    if not video_id:
        return None
    return f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
