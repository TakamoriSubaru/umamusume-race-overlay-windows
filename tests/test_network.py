"""The connection to the Race Overlay server and the races that wait for the Google Sheet."""

import http.server
import threading
import time
import urllib.request

import pytest

from race_overlay import sheetwrite, sources
from race_overlay.sheetqueue import SheetQueue

URL = "https://script.google.com/macros/s/abc/exec"
RACE = [{"name": "A", "place": 1}, {"name": "B", "place": 2}]


def wait_for(app, cond, seconds=5.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not cond():
        app.processEvents()
        time.sleep(0.01)
    assert cond()


@pytest.fixture
def sheet(make_overlay, monkeypatch):
    """An overlay that sends by itself, and a pretend Google that answers with the next item of `answers`."""
    sent, answers = [], []

    def post(url, payload, timeout=40):
        sent.append((url, payload["round"]))
        a = answers.pop(0) if answers else {"ok": True, "group": "Group A", "written": 2}
        if isinstance(a, Exception):
            raise a
        return a

    monkeypatch.setattr(sheetwrite, "post", post)
    w = make_overlay({"sheet_write_auto": True, "sheet_write_url": URL, "sheet_write_round": 2})
    w.sheet_queue_start()
    w._sheet_timer.stop()
    return w, sent, answers


def test_race_is_sent_again_after_a_network_error(app, sheet):
    w, sent, answers = sheet
    answers.append(OSError("no internet"))
    w.sheet_queue_add(RACE)
    wait_for(app, lambda: w.sheet_sending is None)
    assert len(w.sheet_queue.items) == 1 and "1 race waiting" in w.sheet_status
    w.set_setting("sheet_write_round", 3)                # the waiting race still belongs to round 2
    w.sheet_queue_step()
    assert len(sent) == 1                                # not before its waiting time is over
    w.sheet_queue.items[0]["next"] = 0
    w.sheet_queue_step()
    wait_for(app, lambda: not w.sheet_queue.items)
    assert sent == [(URL, 2), (URL, 2)]


def test_a_no_from_the_script_is_not_repeated_but_busy_is(app, sheet):
    w, sent, answers = sheet
    answers.append({"ok": False, "error": "Wrong secret code."})
    w.sheet_queue_add(RACE)
    wait_for(app, lambda: w.sheet_sending is None)
    assert not w.sheet_queue.items and "Wrong secret code" in w.sheet_status
    answers.append({"ok": False, "error": "Exception: Lock timeout"})
    w.sheet_queue_add(RACE)
    wait_for(app, lambda: w.sheet_sending is None)
    assert len(w.sheet_queue.items) == 1


def test_queue_survives_a_restart_and_forgets_old_races(tmp_path):
    path = str(tmp_path / "q.json")
    q = SheetQueue(path)
    q.add(URL, 1, RACE)
    assert [q.failed(q.items[0]) for _ in range(6)] == [15, 30, 60, 120, 240, 300]
    assert q.due() is None
    again = SheetQueue(path)
    assert again.due()["results"] == RACE
    again.items[0]["at"] -= 25 * 3600
    assert again.due() is None and SheetQueue(path).items == []


def test_a_quiet_server_is_not_an_error(monkeypatch):
    connects = []

    class Quiet(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            connects.append(1)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b": hello\n\n")
            self.wfile.flush()
            time.sleep(0.6)

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    real = urllib.request.urlopen
    monkeypatch.setattr(sources.urllib.request, "urlopen", lambda u, timeout=0: real(u, timeout=0.2))
    seen = []
    t = sources.SseThread("http://127.0.0.1:%d" % srv.server_port)
    from PyQt6.QtCore import Qt
    t.status.connect(seen.append, Qt.ConnectionType.DirectConnection)
    t.start()
    time.sleep(1.2)
    t.stop()
    assert t.wait(4000)
    srv.shutdown()
    assert len(connects) >= 3
    assert not [s for s in seen if "not reachable" in s]
    assert len([s for s in seen if s.startswith("Connecting")]) == 1
