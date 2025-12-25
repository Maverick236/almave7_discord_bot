import json
import logging
import sys
from typing import Dict, Any


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        # Create an ISO-like timestamp with microseconds in a cross-platform way
        from datetime import datetime

        ct = datetime.fromtimestamp(record.created)
        timestamp = ct.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ct.microsecond:06d}Z"
        payload: Dict[str, Any] = {
            "timestamp": timestamp,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in getattr(record, "__dict__", {}).items():
            if key.startswith("_") or key in ("args", "msg"):
                continue
            if key in payload:
                continue
            if isinstance(value, str) and any(
                k in key.lower()
                for k in ("password", "secret", "token", "api_key", "authorization")
            ):
                payload[key] = "***redacted***"
            else:
                try:
                    json.dumps(value)
                    payload[key] = value
                except Exception:
                    payload[key] = str(value)
        return json.dumps(payload, separators=(",", ":"))


def get_logger(
    name: str = "almave7.Timestamps.v1", level: int = logging.INFO
) -> logging.Logger:
    logger = logging.getLogger(name)
    # Ensure there is a StreamHandler writing to sys.stdout so test capture works.
    needs_setup = True
    for h in list(logger.handlers):
        try:
            # If an existing handler writes to stdout, we can reuse it
            stream = getattr(h, "stream", None)
            if stream is sys.stdout:
                needs_setup = False
                break
        except Exception:
            continue

    if needs_setup:
        # Remove existing handlers to avoid duplicate outputs
        for h in list(logger.handlers):
            try:
                logger.removeHandler(h)
            except Exception:
                pass
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonLogFormatter())
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return logger
