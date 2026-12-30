#!/usr/bin/env python3
"""Read-only: find videos that did not finish processing on YouTube (no duration, no thumbnails,
or processingStatus other than 'succeeded'). A stuck upload looks fine in the list but can never play.
Usage: check_processing.py [--all]   (default: only videos uploaded in the last 14 days or still scheduled)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload")); sys.path.insert(0, os.path.join(ROOT, ".tools"))
import youtube_upload as U
from datetime import datetime, timezone, timedelta

yt = U.get_service()
up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok = [], None
while True:
    r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    tok = r.get("nextPageToken")
    if not tok:
        break
bad, n = [], 0
cut = datetime.now(timezone.utc) - timedelta(days=14)
for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="status,snippet,contentDetails,processingDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        if "--all" not in sys.argv and pub < cut and not v["status"].get("publishAt"):
            continue
        n += 1
        pd = v.get("processingDetails", {})
        dur = v["contentDetails"].get("duration", "")
        if v["status"]["uploadStatus"] != "processed" or pd.get("processingStatus") not in (None, "succeeded") or dur in ("", "P0D"):
            bad.append((v["id"], v["snippet"]["title"][:60], v["status"]["uploadStatus"], pd.get("processingStatus"), dur))
print(f"checked {n} videos")
for b in bad:
    print("STUCK", *b)
print("all fine" if not bad else f"{len(bad)} stuck: re-upload with  youtube_upload.py <reel.mp4> --replace <old id> --yes")
