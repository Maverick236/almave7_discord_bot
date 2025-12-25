from typing import List
from .models import Chapter


class ChapterValidationError(Exception):
    pass


def validate_chapters(
    chapters: List[Chapter], *, require_start_zero: bool = False
) -> None:
    if not chapters:
        raise ChapterValidationError("Chapter list must not be empty")
    last = -1
    seen_labels = set()
    for idx, ch in enumerate(chapters):
        if idx == 0 and require_start_zero and ch.start_seconds != 0:
            raise ChapterValidationError("First chapter must start at 0 seconds")
        if ch.start_seconds <= last:
            raise ChapterValidationError(
                "Chapters must be strictly increasing by start_seconds"
            )
        if ch.label.strip().lower() in seen_labels:
            raise ChapterValidationError("Duplicate chapter label (case-insensitive)")
        seen_labels.add(ch.label.strip().lower())
        last = ch.start_seconds
