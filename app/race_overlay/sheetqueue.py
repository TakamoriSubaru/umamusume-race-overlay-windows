"""Races that still have to go to the Google Sheet. They wait in a small file, so a placing is not lost when the
internet drops for a moment or the program is closed. (The script never changes a placing that is already in the
sheet, so sending a race a second time does no harm.)"""

import time

from .config import read_json, write_json

FIRST_WAIT, LONGEST_WAIT = 15, 300          # seconds between tries: 15, 30, 60 ... up to 5 minutes
KEEP_SECONDS = 24 * 3600                    # after a day a race is given up


class SheetQueue:
    def __init__(self, path):
        self.path = path
        data = read_json(path, [])
        self.items = [i for i in data if isinstance(i, dict) and {"url", "round", "results", "at"} <= set(i)] \
            if isinstance(data, list) else []
        for i in self.items:
            i["tries"], i["next"] = 0, 0        # a new start: try at once

    def save(self):
        try:
            write_json(self.path, self.items)
        except Exception as e:
            print("could not save sheet-queue.json:", e)

    def add(self, url, round_no, results):
        """The link and the round are kept with the race: changing them later does not send it somewhere else."""
        self.items.append({"url": url, "round": int(round_no), "results": results, "at": time.time(),
                           "tries": 0, "next": 0})
        self.save()

    def due(self):
        """The oldest race whose waiting time is over, or None."""
        now = time.time()
        fresh = [i for i in self.items if now - i["at"] < KEEP_SECONDS]
        if len(fresh) != len(self.items):
            self.items = fresh
            self.save()
        return next((i for i in self.items if i["next"] <= now), None)

    def remove(self, item):
        self.items = [i for i in self.items if i is not item]
        self.save()

    def failed(self, item):
        """Try again later. Returns the seconds until then."""
        wait = min(LONGEST_WAIT, FIRST_WAIT * 2 ** min(item["tries"], 10))
        item["tries"] += 1
        item["next"] = time.time() + wait
        self.save()
        return wait
