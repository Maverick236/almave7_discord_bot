"""
almave7.Timestamps.v1 — canonical timestamp/chapters library for Geezer almave7.
Authoritative name: almave7.Timestamps.v1
Version: v1.0.0
"""

from .version import VERSION
from .format import to_hhmmss, clamp_seconds
from .parser import parse_hhmmss, parse_any_timestamp
from .validator import validate_chapters, ChapterValidationError
from .models import Chapter, Chapters
from .exporter import export_youtube_chapters, export_jsonl
from .logutil import get_logger

__all__ = [
    "VERSION",
    "to_hhmmss",
    "clamp_seconds",
    "parse_hhmmss",
    "parse_any_timestamp",
    "validate_chapters",
    "ChapterValidationError",
    "Chapter",
    "Chapters",
    "export_youtube_chapters",
    "export_jsonl",
    "get_logger",
]
