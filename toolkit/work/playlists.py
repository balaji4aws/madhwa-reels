#!/usr/bin/env python3
"""Make one YouTube playlist per talk and put that talk's reels in it, in order. Safe to run again and again.

Usage:
  python3 .work/playlists.py                       show what would be created and added (changes nothing)
  python3 .work/playlists.py --apply [--max-units 3000] [--slug SLUG ...]

Why: a viewer who finishes one reel can go straight to the next reel of the same talk, which keeps them watching.

What it does:  reads every reel (talk and reel number) from docs/records/SOURCES.md, finds or creates a PUBLIC playlist
for each talk (title: "<talk name> | reels", description: the talk, its speaker and a link to the full talk), and adds the
reels that are not in it yet, in reel-number order. It remembers what it did in .upload/playlists.json and also checks
YouTube itself, so nothing is added twice. It never removes or edits a video or an existing playlist item.

Quota: creating a playlist costs 50 units and adding a reel costs 50 units (YouTube gives about 10,000 a day, and an
upload costs about 1,600). --max-units (default 3000) stops the run before it spends more, so a big backlog is added over
a few days: run it daily (the daily refresh does). Scheduled and private reels can be added; viewers see a reel in the
playlist once it is public.
"""
import argparse, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
ap.add_argument("--max-units", type=int, default=3000)
ap.add_argument("--slug", nargs="*")
ap.add_argument("--quiet", action="store_true")
a = ap.parse_args()
say = (lambda *x: None) if a.quiet else print

from project_config import cfg  # noqa: E402
CH = cfg["channel"]["name"]
names = json.load(open(os.path.join(ROOT, ".work", "talk_names.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, ".work", "talk_names.json")) else {}

talks = {}
for line in open(os.path.join(ROOT, "docs", "records", "SOURCES.md"), encoding="utf-8"):
    m = re.match(r"\| \[([^\]]+)\]\([^)]*\) \| (\d+) · .*?youtu\.be/([\w-]+)", line)
    if m:
        talks.setdefault(m.group(1), []).append((int(m.group(2)), m.group(3)))
for s in talks:
    talks[s].sort()
want = a.slug or list(talks)

ledger_p = os.path.join(ROOT, ".upload", "playlists.json")
ledger = json.load(open(ledger_p)) if os.path.exists(ledger_p) else {"playlists": {}}


def spec(slug):
    p = os.path.join(ROOT, ".work", slug, "reels.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def info(slug):
    sp = spec(slug)
    n = (names.get(slug) or {}).get("name") or sp.get("source_title") or slug
    ser = (names.get(slug) or {}).get("series", "")
    if ser.startswith("Sundarakanda") and "Sundarakanda" not in n:
        n = f"{ser.split(' · ')[0]} · {n}"                 # "Sundarakanda 2016 · Kallapura · Day 4"
    title = f"{n} | reels"[:150]
    bits = [f'Short reels cut from the talk "{sp.get("source_title") or n}"' + (f" by {sp['speaker']}" if sp.get("speaker") else "") + ".",
            "Watch them in order." + (f" Full talk: {sp['source_url']}" if sp.get("source_url") else "")]
    return title, " ".join(bits)[:4900]


U = None
yt = None
units = 0
if a.apply:
    import youtube_upload as U
    yt = U.get_service()
    existing = {}
    tok = None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
        units += 1
        for it in r["items"]:
            existing[it["snippet"]["title"]] = it["id"]
        tok = r.get("nextPageToken")
        if not tok:
            break

created = added = pending = 0
for slug in want:
    if slug not in talks:
        continue
    title, desc = info(slug)
    led = ledger["playlists"].setdefault(slug, {"id": None, "title": title, "added": []})
    ids = [v for _, v in talks[slug]]
    if not a.apply:
        todo = [v for v in ids if v not in led["added"]]
        say(f"{slug:42s} {'playlist exists' if led['id'] else 'will create playlist'}; {len(todo)} of {len(ids)} reels to add")
        pending += len(todo) + (0 if led["id"] else 1)
        continue
    fresh = False
    if not led["id"]:
        if title in existing:
            led["id"] = existing[title]
        else:
            if units + 50 > a.max_units:
                pending += len(ids) + 1
                continue
            r = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": title, "description": desc}, "status": {"privacyStatus": "public"}}).execute()
            units += 50
            led["id"] = r["id"]
            fresh = True
            json.dump(ledger, open(ledger_p, "w"), indent=1)
            created += 1
            say(f"created playlist: {title}")
        led["title"] = title
    # what is already in it on YouTube
    have = set()
    tok = None
    while not fresh:                  # a playlist made a moment ago is empty, and YouTube may not list it yet
        try:
            r = yt.playlistItems().list(part="contentDetails", playlistId=led["id"], maxResults=50, pageToken=tok).execute()
        except Exception as e:
            say(f"  could not read {title} yet ({str(e)[:60]}); will retry next run")
            break
        units += 1
        have |= {i["contentDetails"]["videoId"] for i in r["items"]}
        tok = r.get("nextPageToken")
        if not tok:
            break
    led["added"] = sorted(set(led["added"]) | (have & set(ids)))
    for v in ids:
        if v in have:
            continue
        if units + 50 > a.max_units:
            pending += 1
            continue
        import time as _t
        for _try in range(4):                      # a just-made playlist can take a few seconds to be usable
            try:
                yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": led["id"], "resourceId": {"kind": "youtube#video", "videoId": v}}}).execute()
                units += 50
                added += 1
                led["added"].append(v)
                break
            except Exception as e:
                if _try < 3 and ("404" in str(e) or "playlistNotFound" in str(e) or "backendError" in str(e) or "500" in str(e) or "503" in str(e)):
                    _t.sleep(4)
                    continue
                say(f"  could not add {v} to {title}: {str(e)[:120]}")   # a video that is not ours or was deleted: report and carry on
                break
    json.dump(ledger, open(ledger_p, "w"), indent=1)

if a.apply:
    json.dump(ledger, open(ledger_p, "w"), indent=1)
    say(f"playlists: created {created}, added {added} reels, {pending} still to do (about {units} quota units used)")
else:
    say(f"\n{pending} actions to do (each about 50 quota units). Run with --apply to do them; --max-units limits one run.")
