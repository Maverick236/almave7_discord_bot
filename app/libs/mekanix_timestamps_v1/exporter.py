import json
from typing import Dict, Any
from .format import to_hhmmss
from .models import Chapters


def export_youtube_chapters(chapters: Chapters) -> str:
    out_lines = []
    for ch in chapters.sorted().items:
        stamp = to_hhmmss(ch.start_seconds)
        out_lines.append(f"{stamp} {ch.label}")
    return "\n".join(out_lines)


def export_jsonl(chapters: Chapters) -> str:
    out = []
    for ch in chapters.sorted().items:
        obj: Dict[str, Any] = {"start_seconds": ch.start_seconds, "label": ch.label}
        out.append(json.dumps(obj, separators=(",", ":"), ensure_ascii=False))
    return "\n".join(out)
