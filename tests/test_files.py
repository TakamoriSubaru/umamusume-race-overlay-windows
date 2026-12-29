"""Saved files survive a crash, and updates only take the files they should."""

import io
import json
import zipfile

from race_overlay import config
from race_overlay.databases import PlayersDB
from race_overlay.match import Match
from race_overlay.scoring import ScoreBook
from race_overlay.updater import files_from_zip


def broken_copies(folder, name):
    return [p for p in folder.iterdir() if p.name.startswith(name + ".broken")]


def test_broken_config_is_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_FILE", str(tmp_path / "config.json"))
    (tmp_path / "config.json").write_text('{"settings": {"bg"')
    assert config.load_config() == {}
    config.save_config({"a": 1})
    assert config.load_config() == {"a": 1}
    assert broken_copies(tmp_path, "config.json")[0].read_text() == '{"settings": {"bg"'


def test_config_save_that_fails_keeps_the_old_file(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CONFIG_FILE", str(tmp_path / "config.json"))
    config.save_config({"a": 1})
    config.save_config({"a": 2, "b": object()})          # cannot be written as json
    assert config.load_config() == {"a": 1}


def test_broken_scores_match_and_players_are_kept(tmp_path):
    for name, make in (("scores.json", ScoreBook), ("match.json", Match), ("players.json", PlayersDB)):
        (tmp_path / name).write_text('{"races": [')
        make(str(tmp_path / name)).save()
        assert broken_copies(tmp_path, name)[0].read_text() == '{"races": ['
        json.loads((tmp_path / name).read_text())


def test_update_takes_the_changelog_and_leaves_server_files_alone():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("race-overlay-native-9.9.9/CHANGELOG.md", "## 9.9.9")
        z.writestr("race-overlay-native-9.9.9/icon.png", "ours")
        z.writestr("race-overlay-native-9.9.9/race_overlay/main.py", "x = 1")
        z.writestr("race-overlay-native-9.9.9/Server Files/resources/icon.png", "theirs")
        z.writestr("race-overlay-native-9.9.9/Server Files/CHANGELOG.md", "theirs")
    assert files_from_zip(buf.getvalue()) == {
        "CHANGELOG.md": b"## 9.9.9", "icon.png": b"ours", "race_overlay/main.py": b"x = 1"}
