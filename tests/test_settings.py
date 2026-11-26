"""Tests for saving settings from the Settings dialog."""
import json
from types import SimpleNamespace

import pytest

pytest.importorskip("PySide6.QtWidgets")

import config_loader  # noqa: E402
import settings_dialog  # noqa: E402
from main import IdleMonWindow  # noqa: E402
from settings_dialog import SettingsDialog  # noqa: E402


class StubAudio:
    def __init__(self):
        self.muted = None

    def set_mute(self, muted):
        self.muted = muted


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    path = tmp_path / "config" / "config.json"
    monkeypatch.setattr(settings_dialog.paths, "get_config_file", lambda: path)
    # Restart notices are modal and would block the test run.
    monkeypatch.setattr(settings_dialog.QMessageBox, "information", lambda *args: None)
    return path


def _save(config, qapp, **inputs):
    """Open the dialog on config, apply input changes, save, and return emitted config."""
    dialog = SettingsDialog(config)
    emitted = []
    dialog.settings_changed.connect(emitted.append)
    for key, value in inputs.items():
        widget = dialog.inputs[key]
        widget.setText(value) if isinstance(value, str) else widget.setChecked(value)
    dialog._save_settings()
    return emitted[0]


def test_empty_background_saves_the_default(qapp, config_file):
    config = dict(config_loader.DEFAULT_USER_SETTINGS)

    _save(config, qapp, background_image="  ")

    saved = json.loads(config_file.read_text(encoding="utf-8"))
    assert saved["background_image"] == config_loader.DEFAULT_USER_SETTINGS["background_image"]
    assert not list(config_file.parent.glob("*.tmp"))


def test_second_save_keeps_settings_from_the_first(qapp, config_file):
    window = SimpleNamespace(config=dict(config_loader.DEFAULT_USER_SETTINGS), audio=StubAudio())

    first = _save(window.config, qapp, background_image="custom.png", borderless_mode=True)
    IdleMonWindow.on_settings_changed(window, first)
    second = _save(window.config, qapp, mute_audio=True)
    IdleMonWindow.on_settings_changed(window, second)

    saved = json.loads(config_file.read_text(encoding="utf-8"))
    assert saved == {"background_image": "custom.png", "borderless_mode": True, "mute_audio": True}
    assert window.audio.muted is True
