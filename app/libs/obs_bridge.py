from __future__ import annotations

import sys
import os
from pathlib import Path
from typing import Optional


def _ensure_obs_writer_on_path() -> None:
    """Ensure the local `obs-websocket-kw-args/src` is on sys.path for imports.

    This makes it easy to import `almave7_system.obs_writer` from the companion
    repo when running the bot from the workspace root.
    """
    # repo_root/app/libs -> go up three levels to workspace root
    repo_root = Path(__file__).resolve().parents[3]
    obs_src = repo_root / "obs-websocket-kw-args" / "src"
    if obs_src.exists() and str(obs_src) not in sys.path:
        sys.path.insert(0, str(obs_src))


def send_to_obs(text: str, *, typed: Optional[bool] = None, auto_clear: bool = True, path: Optional[str] = None) -> None:
    """Send `text` to the OBS writer. This is safe to call from a thread.

    If the local `obs-websocket-kw-args` repo is present, prefer that; otherwise
    attempt a normal import (useful when installed as a package).
    """
    _ensure_obs_writer_on_path()
    try:
        from almave7_system import obs_writer
    except Exception:
        # last-ditch: try importing the submodule path
        import importlib

        obs_writer = importlib.import_module("almave7_system.obs_writer")

    # Delegate to the existing writer function
    obs_writer.write_obs(text, auto_clear=auto_clear, typed=typed, path=path)
