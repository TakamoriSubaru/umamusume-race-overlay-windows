"""Loading and saving the program's .json files (config.json in ~/.config/race-overlay-native, scores, players ...)."""

import json
import os
import time

from .constants import CONFIG_FILE


def read_json(path, default=None):
    """The contents of a .json file, or `default` when there is none. A file that cannot be understood (cut off by a
    crash or a full disk) is renamed to <name>.broken-<date> first, so the next save does not wipe out what was in it."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except ValueError:
        aside = "%s.broken-%s" % (path, time.strftime("%Y%m%d-%H%M%S"))
        try:
            os.replace(path, aside)
            print("could not read %s, kept it as %s" % (path, aside))
        except OSError:
            pass
    except OSError:
        pass
    return default


def write_json(path, data, indent=2):
    """Write the new file next to the old one and swap them, so there is always one complete file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
    os.replace(tmp, path)


def load_config():
    cfg = read_json(CONFIG_FILE)
    return cfg if isinstance(cfg, dict) else {}


def save_config(cfg):
    try:
        write_json(CONFIG_FILE, cfg)
    except Exception as e:
        print("could not save config:", e)
