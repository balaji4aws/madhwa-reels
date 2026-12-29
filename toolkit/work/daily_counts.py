#!/usr/bin/env python3
"""Count reels that went public per IST day, read live from YouTube.
Usage: daily_counts.py [YYYY-MM]  (default: month of today)"""
import os, sys, collections
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
import youtube_upload as U  # noqa: E402

ist = timezone(timedelta(hours=5, minutes=30))
month = sys.argv[1] if len(sys.argv) > 1 else datetime.now(ist).strftime("%Y-%m")
yt = U.get_service()
up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok = [], None
while True:
    r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    tok = r.get("nextPageToken")
    if not tok:
        break
by = collections.defaultdict(list)
sched = collections.defaultdict(list)
for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="status,snippet", id=",".join(ids[i:i + 50])).execute()["items"]:
        t = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")).astimezone(ist)
        pa = v["status"].get("publishAt")
        if v["status"]["privacyStatus"] == "public":
            by[t.strftime("%Y-%m-%d")].append(t.strftime("%H:%M"))
        elif pa:
            w = datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ist)
            sched[w.strftime("%Y-%m-%d")].append(w.strftime("%H:%M"))
now = datetime.now(ist)
d = datetime.strptime(month + "-01", "%Y-%m-%d").replace(tzinfo=ist)
print(f"NOW {now:%Y-%m-%d %H:%M} IST   (day: public | still scheduled)")
while d.strftime("%Y-%m") == month:
    k = d.strftime("%Y-%m-%d")
    pub, sc = sorted(by.get(k, [])), sorted(sched.get(k, []))
    flag = "" if len(pub) + len(sc) == 2 else "   <-- not 2"
    print(f"{k}  public {len(pub)} {pub}  scheduled {len(sc)} {sc}{flag}")
    d += timedelta(days=1)
