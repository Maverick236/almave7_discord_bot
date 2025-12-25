import json
from app.libs.mekanix_timestamps_v1 import (
    VERSION,
    to_hhmmss,
    clamp_seconds,
    parse_hhmmss,
    parse_any_timestamp,
    validate_chapters,
    ChapterValidationError,
    Chapter,
    Chapters,
    export_youtube_chapters,
    export_jsonl,
    get_logger,
)


def test_version_constant():
    assert VERSION == "v1.0.0"


def test_format_to_hhmmss_and_clamp():
    assert to_hhmmss(0) == "0:00"
    assert to_hhmmss(59) == "0:59"
    assert to_hhmmss(60) == "1:00"
    assert to_hhmmss(65) == "1:05"
    assert to_hhmmss(3599) == "59:59"
    assert to_hhmmss(3600) == "1:00:00"
    assert to_hhmmss(3661) == "1:01:01"
    assert clamp_seconds(-5) == 0
    assert clamp_seconds(7) == 7


def test_parse_hhmmss_and_any():
    assert parse_hhmmss("1:02:03") == 3723
    try:
        parse_hhmmss("02:03")
        assert False, "expected ValueError"
    except ValueError:
        pass
    assert parse_any_timestamp("2:03") == 123
    assert parse_any_timestamp("1:02:03") == 3723
    try:
        parse_any_timestamp("99:99")
        assert False, "expected ValueError"
    except ValueError:
        pass


def test_validate_chapters_rules():
    ch = [
        Chapter(0, "Intro"),
        Chapter(75, "Fight"),
        Chapter(200, "Boss"),
    ]
    validate_chapters(ch, require_start_zero=True)
    try:
        validate_chapters([], require_start_zero=False)
        assert False, "expected ChapterValidationError"
    except ChapterValidationError:
        pass
    try:
        validate_chapters([Chapter(10, "A"), Chapter(9, "B")])
        assert False, "expected ChapterValidationError"
    except ChapterValidationError:
        pass
    try:
        validate_chapters([Chapter(0, "dup"), Chapter(1, "Dup")])
        assert False, "expected ChapterValidationError"
    except ChapterValidationError:
        pass


def test_exporters_and_ordering():
    ch = Chapters([Chapter(200, "Boss"), Chapter(0, "Intro"), Chapter(75, "Fight")])
    yt = export_youtube_chapters(ch)
    assert yt.splitlines()[0].startswith("0:00 Intro")
    js = export_jsonl(ch).splitlines()
    obj0 = json.loads(js[0])
    assert obj0["start_seconds"] == 0
    assert obj0["label"] == "Intro"


def test_logging_json_formatter_and_redaction(capsys):
    logger = get_logger()
    logger.info("hello", extra={"request_id": "abc", "api_key": "SENSITIVE"})
    out = capsys.readouterr().out.strip()
    data = json.loads(out)
    assert data["message"] == "hello"
    assert data["request_id"] == "abc"
    assert data["api_key"] == "***redacted***"
