"""Shared test set-up: a throw-away home folder and an overlay that never touches the network or your settings."""

import argparse
import os
import sys
import tempfile

HOME = tempfile.mkdtemp(prefix="race-overlay-test-")
for var in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA"):
    os.environ[var] = HOME
os.environ.pop("XDG_CONFIG_HOME", None)
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app"))

import pytest  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402


class FakeSource:
    counts = True

    def stop(self):
        pass


@pytest.fixture(scope="session")
def app():
    return QApplication.instance() or QApplication(["test"])


@pytest.fixture
def make_overlay(app, tmp_path, monkeypatch):
    from race_overlay import config, match, overlay_widget, scoring

    monkeypatch.setattr(config, "CONFIG_FILE", str(tmp_path / "config.json"))
    monkeypatch.setattr(overlay_widget, "_CFG_DIR", str(tmp_path))
    monkeypatch.setattr(overlay_widget, "ScoreBook", lambda: scoring.ScoreBook(str(tmp_path / "scores.json")))

    class TestMatch(match.Match):
        def __init__(self, path=str(tmp_path / "match.json")):
            super().__init__(path)

    monkeypatch.setattr(overlay_widget, "Match", TestMatch)
    made = []

    def make(settings=None):
        args = argparse.Namespace(
            server="http://127.0.0.1:1", images_dir=str(tmp_path / "images"), thumbs_dir="", bg=None, bg_opacity=None,
            on_top=False, frameless=False, transparent=False, chroma=False, chroma_color="#00ff00", reset_window=True,
            no_autosize=False, hold=False, hide_after=3.0, show=False, no_tray=True)
        w = overlay_widget.OverlayWidget(args, {"settings": dict(settings or {})})
        w.source = FakeSource()
        w.timer.stop()
        made.append(w)
        return w

    yield make
    for w in made:
        w.quitting = True
        w._save_timer.stop()
        w.thumbs.quit()
        w.thumbs.wait(3000)
        w.thumbs.pool.shutdown(wait=True)
