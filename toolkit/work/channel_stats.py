#!/usr/bin/env python3
"""Read-only: per-video stats for every public reel we uploaded (Data API + Analytics API).
Run with .upload/.venv/bin/python .work/channel_stats.py [startDate]"""
import sys, datetime, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y
from googleapiclient.discovery import build

yt = y.get_service()
an = build("youtubeAnalytics", "v2", credentials=yt._http.credentials, cache_discovery=False)
ids = []
for line in open(os.path.join(HERE, "..", ".upload", "upload_log.tsv"), encoding="utf-8"):
    for x in line.rstrip("\n").split("\t")[1:]:
        if len(x) == 11 and x.replace("-", "").replace("_", "").isalnum() and x not in ids and not x[:4].isdigit():
            ids.append(x)
# also every reel listed in docs/records/SOURCES.md (the upload log misses the earliest reels)
import re as _re
for _m in _re.finditer(r"youtu\.be/([A-Za-z0-9_-]{11})", open(os.path.join(HERE, "..", "docs", "records", "SOURCES.md"), encoding="utf-8").read()):
    if _m[1] not in ids:
        ids.append(_m[1])
info = {}
for i in range(0, len(ids), 50):
    for it in yt.videos().list(part="snippet,status,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
        info[it["id"]] = it
pub = [v for v, it in info.items() if it["status"]["privacyStatus"] == "public"]
print("uploaded", len(ids), "found", len(info), "public", len(pub))
start = sys.argv[1] if len(sys.argv) > 1 else "2026-11-01"
if not pub:
    sys.exit(0)
rows = []
for i in range(0, len(pub), 200):
    rows += an.reports().query(
        ids="channel==MINE", startDate=start, endDate=datetime.date.today().isoformat(),
        metrics="views,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained",
        dimensions="video", filters="video==" + ",".join(pub[i:i + 200]), maxResults=200, sort="-views").execute().get("rows", [])
print("date       id           views dur  avg%  like cmt shr subs  title")
for r in rows:
    it = info[r[0]]
    print(it["snippet"]["publishedAt"][:10], r[0], f"{r[1]:>5} {round(r[2]):>3}s {round(r[3]):>3}% {r[4]:>4} {r[5]:>3} {r[6]:>3} {r[7]:>3}  ", it["snippet"]["title"][:50])
