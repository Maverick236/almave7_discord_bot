from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Optional

_LOCK = threading.Lock()


def _data_file() -> Path:
    # app/libs -> app
    app_dir = Path(__file__).resolve().parents[1]
    data_dir = app_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "obs_settings.json"


def _load() -> dict:
    path = _data_file()
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save(data: dict) -> None:
    path = _data_file()
    with _LOCK:
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def get_obs_role(guild_id: int) -> Optional[str]:
    data = _load()
    return data.get(str(guild_id))


def set_obs_role(guild_id: int, role_name: str) -> None:
    data = _load()
    data[str(guild_id)] = role_name
    _save(data)


def clear_obs_role(guild_id: int) -> None:
    data = _load()
    data.pop(str(guild_id), None)
    _save(data)
