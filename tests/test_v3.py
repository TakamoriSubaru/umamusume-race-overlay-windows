"""The Broadcast design, what is drawn again and when, and the Windows-only parts."""

import os
import subprocess
import sys
import time

import pytest


def ready(w):
    w.set_preview(True)
    w.slide = w.panel_alpha = 1.0
    w.show()
    return w


def test_font_is_there(app):
    from race_overlay import broadcast
    assert broadcast.font_family().startswith("Barlow")


@pytest.mark.parametrize("skin", ["broadcast", "classic"])
@pytest.mark.parametrize("style", ["full", "compact"])
def test_every_design_draws(make_overlay, skin, style):
    w = ready(make_overlay({"skin": skin, "tower_style": style}))
    for t in (0.0, 10.0, 34.0, 60.0):
        w.compute(t)
        assert not w.grab().isNull()
    for board, sample in ((w.board, w.sample_results()), (w.luck, w.sample_luck()), (w.mboard, w.sample_match())):
        board.set_data(*sample)
        board.slide = 1.0
        assert not board.grab().isNull()


def test_a_row_is_kept_until_it_changes(make_overlay):
    w = ready(make_overlay())
    w.compute(1.0)
    w.grab()
    h = w.horses[0]
    first = h.row_pm
    w.grab()
    assert h.row_pm is first
    w.set_setting("accent", "#00ff00")
    w.grab()
    assert h.row_pm is not first


def test_gaps_wait_a_tenth_of_a_second(make_overlay):
    w = ready(make_overlay())
    w.compute(2.0)
    before = [h.gap_lines for h in w.horses]
    w.compute(2.03)
    assert [h.gap_lines for h in w.horses] == before
    w.compute(2.5)
    assert [h.gap_lines for h in w.horses] != before


def test_it_rests_without_a_race_and_wakes_up(make_overlay):
    from race_overlay.overlay_widget import BUSY_MS, IDLE_MS
    w = make_overlay()
    w.tick()
    assert w.timer.interval() == IDLE_MS
    w.set_preview(True)
    w.tick()
    assert w.timer.interval() == BUSY_MS


def test_many_changes_are_saved_once(app, make_overlay, monkeypatch):
    from race_overlay import overlay_widget
    saved = []
    monkeypatch.setattr(overlay_widget, "save_config", lambda cfg: saved.append(cfg["settings"]["text_scale"]))
    w = make_overlay()
    for i in range(20):
        w.set_setting("text_scale", 1.0 + i / 100.0)
    end = time.monotonic() + 1.0
    while time.monotonic() < end:
        app.processEvents()
    assert saved == [1.19]


def test_clock_of_the_race_before_is_forgotten(make_overlay):
    w = make_overlay()
    w.clock_active, w.last_clock_time = True, 80.0
    w.on_race({"replay": ""}, {})
    assert not w.clock_active and w.last_clock_time == 0.0


def test_update_takes_the_fonts():
    from race_overlay.updater import update_key
    assert update_key("x/race_overlay/fonts/OFL.txt") == "race_overlay/fonts/OFL.txt"
    assert update_key("x/race_overlay/other/evil.py") is None


def test_preview_leaves_the_real_race_alone(app, make_overlay):
    from race_overlay.appui import TowerPreview
    w = ready(make_overlay())
    w.compute(5.0)
    before = {k: getattr(w, k) for k in TowerPreview.STATE}
    for skin in ("classic", "broadcast"):
        for style in ("full", "compact"):
            w.set_setting("skin", skin)
            w.set_setting("tower_style", style)
            before = {k: getattr(w, k) for k in TowerPreview.STATE}
            pv = TowerPreview(w)
            pv.resize(246, 300)
            pv.fit()
            assert not pv.grab().isNull()
            assert all(getattr(w, k) is before[k] or getattr(w, k) == before[k] for k in TowerPreview.STATE)


def test_small_window_hides_the_preview(app, make_overlay):
    w = make_overlay()
    w.open_settings()
    w.dialog.resize(1100, 700)
    app.processEvents()
    assert not w.dialog.previews[0].isHidden()
    w.dialog.resize(900, 600)
    app.processEvents()
    assert w.dialog.previews[0].isHidden()
    w.dialog.close()


def run_demo(w, monkeypatch, app):
    """Play the demo with a clock of our own. Returns the seconds each board was first seen at."""
    from race_overlay import overlay_widget
    clock = [1000.0]
    monkeypatch.setattr(overlay_widget.time, "monotonic", lambda: clock[0])
    w.set_level("tournament", rebuild=False)
    w._last_tick = clock[0]
    w.play_demo()
    w._demo_timer.stop()
    seen = {}
    for i in range(900):
        clock[0] += 0.1
        if w.demo_on:
            w.demo_step()
        w.tick()
        for name in ("board", "standings", "luck", "mboard"):
            if getattr(w, name).isVisible():
                seen.setdefault(name, i / 10.0)
    return seen


def test_demo_shows_the_boards_and_saves_nothing(app, make_overlay, monkeypatch, tmp_path):
    w = make_overlay({"luck_board": True})
    seen = run_demo(w, monkeypatch, app)
    assert set(seen) == {"board", "standings", "luck"} and seen["board"] < seen["luck"] < seen["standings"]
    assert w.standings.rows[0]["score"] > w.standings.rows[-1]["score"]
    assert not w.book.races and not (tmp_path / "race-data.jsonl").exists() and w.sheet_last is None
    assert not w.demo_on and not w.racing
    w.set_standings_pinned(True)                    # the made-up points are gone again
    assert w.standings.demo is None


def test_demo_with_a_team_match(app, make_overlay, monkeypatch):
    w = make_overlay({"match_mode": True})
    assert "mboard" in run_demo(w, monkeypatch, app) and not w.match.races


def test_a_real_race_stops_the_demo(make_overlay):
    w = make_overlay()
    w.play_demo()
    w.on_clock({"active": False})
    assert w.demo_on                                # the idle clock of the server does not
    w.on_race({"replay": ""}, {})
    assert not w.demo_on


def test_design_on_stream_is_classic_by_default(make_overlay):
    assert not make_overlay().broadcast()


windows = pytest.mark.skipif(sys.platform != "win32", reason="Windows only")


@windows
def test_running_programs_are_found():
    from race_overlay.util import process_running, windows_process_names
    assert os.path.basename(sys.executable).lower() in windows_process_names()
    assert not process_running("no-such-program-123")


@windows
def test_update_helper_with_special_letters(tmp_path):
    from race_overlay.autoupdate import update_script
    src, dst, work = tmp_path / "neu José サクラ", tmp_path / "alt José サクラ", tmp_path / "work"
    for d in (src, dst, work, dst / "Server Files"):
        d.mkdir()
    (src / "new.txt").write_text("new")
    (dst / "Server Files" / "keep.txt").write_text("keep")
    script = work / "apply.cmd"
    text = update_script(str(src), str(dst), "none.exe", 999999, "", str(work)).replace('start ""', "rem")
    script.write_text(text, encoding="utf-8", newline="")
    subprocess.run(["cmd", "/c", str(script)], timeout=60, cwd=str(tmp_path))
    assert (dst / "new.txt").read_text() == "new"
    assert (dst / "Server Files" / "keep.txt").exists()
