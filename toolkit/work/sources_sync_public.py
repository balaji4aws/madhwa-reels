#!/usr/bin/env python3
"""Mark SOURCES.md rows 'goes live DATE, H AM/PM IST' as plain 'DATE' once
the video is public on YouTube (read live), and refresh 'Last published'.
Usage (from the .upload venv python, run from anywhere): sources_sync_public.py"""
import os, re, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
import youtube_upload as U  # noqa: E402

DOC = os.path.join(ROOT, "docs", "records", "SOURCES.md")
text = open(DOC, encoding="utf-8").read()
row_re = re.compile(r"^(\| \[[^\]]+\]\([^)]*\) \| [^|]+\| )goes live (\d{4}-\d\d-\d\d), (\d+) ([AP])M IST( \| \[youtu\.be/([\w-]+)\]\([^)]*\) \|)$", re.M)
ids = sorted({m.group(6) for m in row_re.finditer(text)})
yt = U.get_service()
status = {}
for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="status", id=",".join(ids[i:i + 50])).execute()["items"]:
        status[v["id"]] = v["status"]["privacyStatus"]

latest = None
ist = timezone(timedelta(hours=5, minutes=30))


def sub(m):
    global latest
    vid = m.group(6)
    if status.get(vid) != "public":
        return m.group(0)
    h = int(m.group(3)) % 12 + (12 if m.group(4) == "P" else 0)
    dt = datetime.strptime(m.group(2), "%Y-%m-%d").replace(hour=h, tzinfo=ist)
    latest = max(latest, dt) if latest else dt
    return f"{m.group(1)}{m.group(2)}{m.group(5)}"


text2 = row_re.sub(sub, text)
if latest:
    h = latest.hour
    lab = f"{h if 0 < h <= 12 else (12 if h == 0 else h - 12)} {'AM' if h < 12 else 'PM'} IST"
    text2 = re.sub(r"Last published: \*\*[^*]+\*\*", f"Last published: **{latest:%Y-%m-%d}, {lab}**", text2)
open(DOC, "w", encoding="utf-8").write(text2)
pub = sum(1 for v in status.values() if v == "public")
print(f"checked {len(ids)} scheduled rows; {pub} now public; last published {latest}")
