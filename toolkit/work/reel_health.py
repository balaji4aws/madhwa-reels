#!/usr/bin/env python3
"""Check that every reel the pages show as public still is, and can be played on a web page.

Usage:  python3 .work/reel_health.py [--quiet]

Reads the public reels from docs/records/SOURCES.md and asks YouTube about each one (about 3 requests, 1 quota unit each).
It finds reels that are
  gone      deleted, or no longer on this channel
  private   switched to private (a reel scheduled for later is NOT checked here; only rows already marked public)
  noembed   public, but embedding is switched off, so the pop-up player would show an error
  stuck     uploaded but never finished processing
and writes .work/reel_health.json. The page build reads that file: gone and private reels are left out of the library,
the talk pages, the feed and the share pages, and a noembed reel opens on YouTube instead of in the pop-up.
To switch embedding back on:  python3 .work/embed_fix.py --apply   (it changes nothing else about a video).
Exit code 1 when anything is wrong. Nothing on YouTube is changed by this script.
"""
import argparse, datetime, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
ap = argparse.ArgumentParser()
ap.add_argument("--quiet", action="store_true")
a = ap.parse_args()

rows = []
for line in open(os.path.join(ROOT, "docs", "records", "SOURCES.md"), encoding="utf-8"):
    m = re.match(r"\| \[([^\]]+)\]\([^)]*\) \| (\d+) · (.*?) \| (.*?) \| \[youtu\.be/([\w-]+)\]", line)
    if m and not m.group(4).lower().startswith("goes live"):
        rows.append((m.group(1), int(m.group(2)), m.group(3), m.group(5)))
ids = [r[3] for r in rows]

import youtube_upload as U
yt = U.get_service()
got = {}
for i in range(0, len(ids), 50):
    for v in yt.videos().list(part="status,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", []):
        got[v["id"]] = v

gone, private, noembed, stuck = [], [], [], []
title = {r[3]: f"{r[0]} reel {r[1]:02d}: {r[2]}" for r in rows}
for vid in ids:
    v = got.get(vid)
    if not v:
        gone.append(vid)
        continue
    st = v["status"]
    if st.get("privacyStatus") == "private":
        private.append(vid)
    elif st.get("uploadStatus") != "processed" or v["contentDetails"].get("duration", "P0D") in ("P0D", ""):
        stuck.append(vid)
    elif st.get("embeddable") is False:
        noembed.append(vid)

out = {"checked": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "count": len(ids),
       "gone": gone, "private": private, "noembed": noembed, "stuck": stuck}
json.dump(out, open(os.path.join(ROOT, ".work", "reel_health.json"), "w"), indent=1)

bad = len(gone) + len(private) + len(noembed) + len(stuck)
if not a.quiet or bad:
    print(f"Checked {len(ids)} public reels: " + ("all are public, playable and embeddable." if not bad else f"{bad} need attention."))
    for label, lst, hint in (("GONE (deleted or not on this channel; dropped from the pages)", gone, ""), ("PRIVATE (dropped from the pages)", private, ""),
                             ("EMBEDDING OFF (opens on YouTube instead of the pop-up)", noembed, "fix: python3 .work/embed_fix.py --apply"),
                             ("STUCK IN PROCESSING", stuck, "fix: re-upload with youtube_upload.py <reel.mp4> --replace <id> --yes")):
        if lst:
            print(f"  {label}" + (f"   {hint}" if hint else ""))
            for v in lst:
                print(f"    {v}  {title.get(v, '')}")
sys.exit(1 if bad else 0)
