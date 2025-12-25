from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Chapter:
    start_seconds: int
    label: str

    def __post_init__(self):
        if self.start_seconds < 0:
            raise ValueError("start_seconds must be >= 0")
        if not self.label or not self.label.strip():
            raise ValueError("label must be non-empty")


@dataclass(frozen=True)
class Chapters:
    items: List[Chapter]

    def sorted(self) -> "Chapters":
        return Chapters(sorted(self.items, key=lambda c: c.start_seconds))
