#!/usr/bin/env python3
"""List (and with --apply, enable embedding for) reels in docs/records/SOURCES.md that are public but not embeddable.
Only status.embeddable changes; privacy, schedule, title and description are untouched."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y

apply = "--apply" in sys.argv
yt = y.get_service()
ids = list(dict.fromkeys(re.findall(r"youtu\.be/([A-Za-z0-9_-]{11})", open(os.path.join(HERE, "..", "docs", "records", "SOURCES.md"), encoding="utf-8").read())))
for i in range(0, len(ids), 50):
    for it in yt.videos().list(part="status,snippet", id=",".join(ids[i:i + 50])).execute()["items"]:
        st = it["status"]
        if st.get("embeddable") is False:
            print(it["id"], st["privacyStatus"], "|", it["snippet"]["title"][:60])
            if apply:
                st["embeddable"] = True
                yt.videos().update(part="status", body={"id": it["id"], "status": st}).execute()
                print("   -> embedding enabled")
