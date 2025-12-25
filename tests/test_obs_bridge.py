import sys
from pathlib import Path


def test_send_to_obs_callable():
    from app.libs import obs_bridge

    assert callable(obs_bridge.send_to_obs)
