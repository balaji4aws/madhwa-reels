#!/usr/bin/env python3
"""Read-only: can each reel in docs/records/SOURCES.md be played in an embedded player? (status.embeddable + privacy)"""
import collections, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y

yt = y.get_service()
ids = list(dict.fromkeys(re.findall(r"youtu\.be/([A-Za-z0-9_-]{11})", open(os.path.join(HERE, "..", "docs", "records", "SOURCES.md"), encoding="utf-8").read())))
res = []
for i in range(0, len(ids), 50):
    for it in yt.videos().list(part="status", id=",".join(ids[i:i + 50])).execute()["items"]:
        res.append((it["status"]["privacyStatus"], it["status"].get("embeddable")))
print(len(ids), "ids;", len(res), "found on the channel")
print(collections.Counter(res))
