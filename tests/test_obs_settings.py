import json

from pathlib import Path


def test_set_get_clear(tmp_path, monkeypatch):
    # import here to ensure module uses monkeypatched helpers
    from app.libs import obs_settings

    file_path = tmp_path / "obs_settings.json"

    # Monkeypatch the _data_file function to use our temp file
    monkeypatch.setattr(obs_settings, "_data_file", lambda: file_path)

    # Ensure empty at start
    assert obs_settings.get_obs_role(111) is None

    # Set a role and read it back
    obs_settings.set_obs_role(111, "TestRole")
    assert obs_settings.get_obs_role(111) == "TestRole"

    # Clear and verify
    obs_settings.clear_obs_role(111)
    assert obs_settings.get_obs_role(111) is None
