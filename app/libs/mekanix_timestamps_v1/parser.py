import re

_TS_ANY = re.compile(r"^(?:(\d+):)?([0-5]?\d):([0-5]?\d)$")  # H:MM:SS or MM:SS
_TS_HHMMSS = re.compile(r"^(\d+):([0-5]\d):([0-5]\d)$")


def parse_hhmmss(text: str) -> int:
    m = _TS_HHMMSS.match(text.strip())
    if not m:
        raise ValueError("Invalid HH:MM:SS")
    h, mnt, sec = map(int, m.groups())
    return h * 3600 + mnt * 60 + sec


def parse_any_timestamp(text: str) -> int:
    s = text.strip()
    m = _TS_ANY.match(s)
    if not m:
        raise ValueError("Invalid timestamp (expected H:MM:SS or MM:SS)")
    h = int(m.group(1)) if m.group(1) else 0
    mnt = int(m.group(2))
    sec = int(m.group(3))
    if mnt >= 60 or sec >= 60:
        raise ValueError("Minutes/seconds out of range")
    return h * 3600 + mnt * 60 + sec
