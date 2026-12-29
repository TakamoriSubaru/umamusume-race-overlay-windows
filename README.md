# Umamusume Race Overlay (Windows)

A live race scoreboard for Uma Musume streams, made for OBS. This version runs on Windows 10 and 11.

![Race tower](.github/docs/tower.png)

## Features

- Live positions, gaps and finish times
- Results, points, team match and skill luck boards
- Reads points from Google Sheets and can fill them in
- Colour sets, player pictures and size options
- Built-in updates

## Tech stack

Python 3.9+, PyQt6, Server-Sent Events, Google Sheets, GitHub Actions

## My role

I started and maintain this project: idea, features, testing with real community events, and releases. The code was written together with Claude (Anthropic), as the commit history shows.

## Technical highlights

- **OBS could not capture the original tool on Linux.** This version draws a native window that it can: [`overlay_widget.py`](app/race_overlay/overlay_widget.py)
- **Live data that recovers.** A background thread listens to the race server and reconnects by itself: [`sources.py`](app/race_overlay/sources.py)
- **Player names are messy.** Club tags, spaces and full-width letters are ignored when matching: [`match.py`](app/race_overlay/match.py)

## How to run

Download the latest version from [Releases](https://github.com/TakamoriSubaru/umamusume-race-overlay-windows/releases/latest). It needs the separate community tool *Race Overlay*, which reads the race data and is not included. Setup steps are in [GUIDE.md](https://github.com/TakamoriSubaru/umamusume-race-overlay-windows/blob/main/GUIDE.md), and every option is explained in [MANUAL.md](https://github.com/TakamoriSubaru/umamusume-race-overlay-windows/blob/main/MANUAL.md).

Unofficial fan project, not affiliated with Cygames.
