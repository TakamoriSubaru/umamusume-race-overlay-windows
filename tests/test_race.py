"""Places, points and the tower's own settings."""

import pytest


def load_race(w, npcs=()):
    """The built-in 8 uma preview race, finished; the runners in `npcs` have no trainer name."""
    sim, payload, rmap, fins = w.build_preview_race()
    for i in npcs:
        payload["runners"][i]["trainer"] = ""
    w.setup_race(sim, payload, rmap)
    w.compute(max(fins) + 0.001)
    return sorted(range(len(fins)), key=lambda i: fins[i])


@pytest.mark.parametrize("players_only", [False, True])
def test_places_follow_the_finish_times(make_overlay, players_only):
    w = make_overlay({"players_only": players_only})
    order = load_race(w, npcs=(0, 3, 6))
    entries = w.results_entries()
    assert [e["h"].frame_idx for e in entries] == order
    assert [e["place"] for e in entries] == list(range(1, 9))


@pytest.mark.parametrize("players_only", [False, True])
def test_points_count_only_players(make_overlay, players_only):
    w = make_overlay({"players_only": players_only, "scoring": True})
    order = load_race(w, npcs=(0, 3, 6))
    w.on_race_finished()
    got = {r["name"]: r["score"] for r in w.book.totals()}
    players = [i for i in order if i not in (0, 3, 6)]
    assert got == {"Player %d" % (i + 1): 5 - k for k, i in enumerate(players)}


def test_row_style_and_style_badge_are_separate(make_overlay):
    w = make_overlay()
    w.set_setting("row_style", "cards")
    w.set_setting("row_badge", False)
    assert w.s["row_style"] == "cards" and w.s["row_badge"] is False


@pytest.mark.parametrize("old,style,badge", [(False, "default", False), (True, "default", True), ("cards", "cards", True)])
def test_old_row_style_setting_is_understood(make_overlay, old, style, badge):
    w = make_overlay({"row_style": old})
    assert (w.s["row_style"], w.s["row_badge"]) == (style, badge)


def test_result_of_another_race_is_not_used(make_overlay):
    """/latest-result can still hold the race before: its umas must not replace the ones that run now."""
    w = make_overlay()
    _sim, payload, rmap, _f = w.build_preview_race()
    old = {fo: dict(r, chara_id=1050 + fo, card_id=(1050 + fo) * 100 + 1) for fo, r in rmap.items()}
    assert [h.chara_id for h in w.build_horses(payload, old)] == [r["charaId"] for r in payload["runners"]]


def test_fmt_time_never_shows_sixty_seconds():
    from race_overlay.util import fmt_time
    assert fmt_time(59.996) == "1:00.00"
    assert fmt_time(119.997) == "2:00.00"
    assert fmt_time(95.3) == "1:35.30"
    assert fmt_time(8.5) == "8.50"
    assert fmt_time(0) == "0.00"


def test_every_settings_tab_opens(app, make_overlay):
    w = make_overlay()
    w.open_settings()
    tabs = w.dialog._tabs
    for i in range(tabs.count()):
        tabs.setCurrentIndex(i)
        app.processEvents()
    assert tabs.count() >= 6
    w.dialog.close()
