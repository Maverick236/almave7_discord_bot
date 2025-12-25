from datetime import timedelta


def clamp_seconds(value: int) -> int:
    if value < 0:
        return 0
    return int(value)


def to_hhmmss(seconds: int) -> str:
    s = clamp_seconds(seconds)
    td = timedelta(seconds=s)
    total = int(td.total_seconds())
    h = total // 3600
    m = (total % 3600) // 60
    sec = total % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"
