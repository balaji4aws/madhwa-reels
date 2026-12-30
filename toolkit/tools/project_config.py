"""Project settings: the channel's identity, publishing slots and speech-to-text choice.

Reads <project>/config.json (your own, git-ignored) and falls back to examples/config.example.json.
Every script imports `cfg` from here instead of hard-coding the channel name, URL, slots or paths.
"""
import json
import os
from datetime import timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

_DEFAULTS = {
    "channel": {"name": "Your Channel", "handle": "@yourchannel", "url": "https://www.youtube.com/@yourchannel",
                "icon": ".assets/channel_icon.jpg"},
    "title_suffix": " \U0001F64F | Your Channel",
    "base_hashtag": "#YourChannel",
    "youtube": {"category_id": "22", "made_for_kids": False},
    "slots": {"utc_offset": "+05:30", "times": ["13:00", "19:00"]},
    "asr": {"backend": "none", "language": "kn", "pipeline_path": ""},
    "site": {"library_url": "", "explorer_url": "", "goatcounter": "", "contact_email": "", "deploy_command": ""},
}


def _merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load():
    cfg = _DEFAULTS
    for name in ("examples/config.example.json", "config.json"):
        p = os.path.join(ROOT, *name.split("/"))
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                cfg = _merge(cfg, {k: v for k, v in json.load(f).items() if not k.startswith("_")})
    return cfg


cfg = load()


def tz():
    """The publishing time zone as a fixed UTC offset, e.g. +05:30."""
    s = cfg["slots"]["utc_offset"]
    sign = -1 if s.startswith("-") else 1
    h, m = s.lstrip("+-").split(":")
    return timezone(sign * timedelta(hours=int(h), minutes=int(m)))


def slots():
    """Daily publishing slots as a tuple of (hour, minute)."""
    return tuple((int(t.split(":")[0]), int(t.split(":")[1])) for t in cfg["slots"]["times"])


def path(rel):
    """Resolve a path from the config relative to the project folder."""
    return rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
