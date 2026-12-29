# Umamusume Race Overlay (Windows)

A live race scoreboard for Uma Musume streams, made for OBS. This version runs on Windows 10 and 11.

![Demo: the tower during a race, the boards after it and the app](.github/docs/demo.gif)

## Quick start

1. Download the zip that ends in `DOWNLOAD-THIS.zip` from [Releases](https://github.com/TakamoriSubaru/umamusume-race-overlay-windows/releases/latest) and extract it.
2. Start `UmaRaceOverlay.exe`.
3. Press **Play a demo race** to see everything without the game.
4. In OBS add a **Window Capture** source and pick *Umamusume Race Overlay (Windows)*.

The [setup guide](GUIDE.md) goes through every step, and the [manual](MANUAL.md) explains every option.

## Features

- Live positions, gaps and finish times
- Results, points, team match and skill luck boards
- Reads points from Google Sheets and can fill them in
- Colour sets, player pictures and size options, with a live preview
- A demo race that needs no game
- Built-in updates

## Tech stack

Python 3.9+, PyQt6, Server-Sent Events, Google Sheets, GitHub Actions

## My role

I started and maintain this project: idea, features, testing with real community events, and releases. The code was written together with Claude (Anthropic), as the commit history shows.

## Technical highlights

- **OBS could not capture the original tool on Linux.** This version draws a native window that it can: [`overlay_widget.py`](app/race_overlay/overlay_widget.py)
- **Live data that recovers.** A background thread listens to the race server and reconnects by itself: [`sources.py`](app/race_overlay/sources.py)
- **Player names are messy.** Club tags, spaces and full-width letters are ignored when matching: [`match.py`](app/race_overlay/match.py)

## Run from source

```bash
pip install PyQt6 pytest
python app/race_overlay_native.py --no-game-link
python -m pytest tests
```

The race data comes from the separate community tool *Race Overlay*. It is in the download, but not in this repository.

Unofficial fan project, not affiliated with Cygames.
