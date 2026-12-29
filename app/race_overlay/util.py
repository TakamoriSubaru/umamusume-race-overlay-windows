"""Small helpers (HTTP, process list, time text, opening folders)."""

import os
import urllib.request
from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices

from .constants import IS_WINDOWS, TMP_DIR



def http_get(url, timeout=5):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (RaceOverlayNative)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def process_running(needle):
    """True if any running process has `needle` (case-insensitive) in its command line."""
    if IS_WINDOWS:
        return any(needle.lower() in n for n in windows_process_names())
    needle = needle.lower().encode()
    me = str(os.getpid())
    try:
        pids = [d for d in os.listdir("/proc") if d.isdigit() and d != me]
    except OSError:
        return False
    for pid in pids:
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as f:
                cmd = f.read().lower()
        except OSError:
            continue
        if needle in cmd and b"race_overlay_native" not in cmd:
            return True
    return False


def windows_process_names():
    """Lower case names of the running programs (Windows). [] when the list cannot be read. Asks Windows directly:
    starting tasklist.exe every two seconds during a race costs the game frames."""
    import ctypes
    from ctypes import wintypes

    class Entry(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", wintypes.WCHAR * 260)]
    try:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        for fn in (k.Process32FirstW, k.Process32NextW):
            fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        snap = k.CreateToolhelp32Snapshot(0x00000002, 0)          # 2 = the processes
        if not snap or snap == ctypes.c_void_p(-1).value:
            return []
        names, e = [], Entry()
        e.dwSize = ctypes.sizeof(Entry)
        try:
            ok = k.Process32FirstW(snap, ctypes.byref(e))
            while ok:
                names.append(e.szExeFile.lower())
                ok = k.Process32NextW(snap, ctypes.byref(e))
        finally:
            k.CloseHandle(snap)
        return names
    except Exception:
        return []


SERVER_MARKER = os.path.join(TMP_DIR, "race-overlay-server.started")


def stop_started_server():
    """Close Race Overlay's server (server.exe) when the overlay quits. Returns how many processes were stopped.
    Only server.exe is closed: a Race Overlay window you opened yourself stays. Windows: closes what this
    program started. Linux: asks every server.exe to stop, and forces the ones that do not."""
    if IS_WINDOWS:
        from .winserver import stop_started
        return stop_started()
    import signal
    import time
    me = os.getpid()

    def server_pids():
        try:
            pids = [int(d) for d in os.listdir("/proc") if d.isdigit() and int(d) != me]
        except OSError:
            return []
        found = []
        for pid in pids:
            try:
                with open("/proc/%d/cmdline" % pid, "rb") as f:
                    cmd = f.read().lower()
            except OSError:
                continue
            first = cmd.split(b"\0")[0]
            if first.endswith(b"server.exe") or (b"server.exe" in cmd and b"wine" in first):
                found.append(pid)
        return found

    todo = server_pids()
    for pid in todo:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    for _ in range(15):                          # up to 1.5 s to stop by itself
        if not any(os.path.exists("/proc/%d" % p) for p in todo):
            break
        time.sleep(0.1)
    for pid in todo:                             # still there: force it
        if os.path.exists("/proc/%d" % pid):
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
    try:
        os.remove(SERVER_MARKER)
    except OSError:
        pass
    return len(todo)


def install_exit_hooks(quit_cb, stop_cb):
    """Also stop the server when the overlay is ended from outside: Ctrl+C or closing the terminal
    (quit_cb = the normal quit) and, as a last resort, when Python exits (stop_cb)."""
    import atexit
    import signal
    for name in ("SIGINT", "SIGTERM", "SIGHUP"):
        sig = getattr(signal, name, None)
        if sig is None:
            continue
        try:
            signal.signal(sig, lambda *_a: quit_cb())
        except (ValueError, OSError):
            pass
    atexit.register(stop_cb)


def _safe_listdir(folder):
    try:
        return [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))]
    except OSError:
        return []


def fmt_time(s):
    if not s or s < 0:
        return "0.00"
    m, c = divmod(int(round(s * 100)), 6000)        # in hundredths first, so 119.997 is 2:00.00 and never 1:60.00
    return "%d:%02d.%02d" % (m, c // 100, c % 100) if m > 0 else "%d.%02d" % (c // 100, c % 100)


def open_folder(path):
    os.makedirs(path, exist_ok=True)
    QDesktopServices.openUrl(QUrl.fromLocalFile(path))
