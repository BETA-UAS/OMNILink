import json

from main import load_config


def test_user_config_survives_source_updates(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    user_config = tmp_path / ".config" / "omnilink" / "settings.json"
    user_config.parent.mkdir(parents=True)
    user_config.write_text(json.dumps({"device": "custom"}), encoding="utf-8")

    assert load_config() == {"device": "custom"}


def test_config_environment_override_takes_priority(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    user_config = tmp_path / ".config" / "omnilink" / "settings.json"
    user_config.parent.mkdir(parents=True)
    user_config.write_text(json.dumps({"device": "user"}), encoding="utf-8")
    selected = tmp_path / "selected.json"
    selected.write_text(json.dumps({"device": "selected"}), encoding="utf-8")
    monkeypatch.setenv("OMNILINK_CONFIG", str(selected))

    assert load_config() == {"device": "selected"}
