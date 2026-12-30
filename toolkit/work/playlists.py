#!/usr/bin/env python3
"""YouTube playlists for the channel: one per talk, one per series (for series with several talks), and a link to them
in every reel's description. Safe to run again and again.

Usage:
  python3 .work/playlists.py                       show what would be created, added and linked (changes nothing)
  python3 .work/playlists.py --apply [--max-units 3000] [--max-desc-units 3000] [--slug SLUG ...] [--no-descriptions]

Why: a viewer who finishes one reel can go straight to the next reel of the same talk (or the whole series), which keeps
them watching.

What it does:
  1. finds or creates a PUBLIC playlist for each talk ("<talk name> | reels") and for each series that has more than one
     talk ("<series> | all reels"), and adds the reels that are not in them yet, in talk and reel-number order;
  2. adds one or two lines to each reel's description, just above its hashtags:
         ▶ More reels from this talk: https://www.youtube.com/playlist?list=...
         ▶ Every reel from <series>: https://www.youtube.com/playlist?list=...
     (only once per reel; a reel whose description already holds a playlist link is left alone). Title, tags, category and
     the publish time are kept exactly as they are. Views are not affected.
It remembers its work in .upload/playlists.json and also checks YouTube itself, so nothing is added twice. It never removes
or edits a video's media, a playlist item or an existing playlist.

Quota: creating a playlist, adding a reel and updating a description each cost 50 units (YouTube gives about 10,000 a day
and an upload costs about 1,600). The two limits stop a run before it spends more, so a big backlog is done over a few days:
the daily refresh runs this every day. Scheduled and private reels can be added; viewers see a reel in a playlist once it is
public.
"""
import argparse, json, os, re, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
ap.add_argument("--max-units", type=int, default=3000, help="quota for creating playlists and adding reels")
ap.add_argument("--max-desc-units", type=int, default=3000, help="quota for updating descriptions")
ap.add_argument("--slug", nargs="*")
ap.add_argument("--no-descriptions", action="store_true")
ap.add_argument("--quiet", action="store_true")
a = ap.parse_args()
say = (lambda *x: None) if a.quiet else print

names = {}
if os.path.exists(os.path.join(ROOT, ".work", "talk_names.json")):
    names = json.load(open(os.path.join(ROOT, ".work", "talk_names.json"), encoding="utf-8"))

# every reel, in talk and reel order, from the record
talks = {}
order = []
for line in open(os.path.join(ROOT, "docs", "records", "SOURCES.md"), encoding="utf-8"):
    m = re.match(r"\| \[([^\]]+)\]\([^)]*\) \| (\d+) · .*?youtu\.be/([\w-]+)", line)
    if m:
        if m.group(1) not in talks:
            order.append(m.group(1))
        talks.setdefault(m.group(1), []).append((int(m.group(2)), m.group(3)))
for s in talks:
    talks[s].sort()
want = [s for s in order if not a.slug or s in a.slug]

series_of = {s: (names.get(s) or {}).get("series", "") for s in talks}
series_talks = {}
for s in order:
    series_talks.setdefault(series_of[s], []).append(s)
multi = {se: sl for se, sl in series_talks.items() if se and len(sl) > 1}

ledger_p = os.path.join(ROOT, ".upload", "playlists.json")
ledger = json.load(open(ledger_p)) if os.path.exists(ledger_p) else {}
ledger.setdefault("playlists", {})
ledger.setdefault("described", [])


def save():
    json.dump(ledger, open(ledger_p, "w"), indent=1)


def _quota_stop(e):
    """YouTube says today's quota is used up: save what we did and stop quietly; tomorrow's run carries on."""
    if any(x in str(e) for x in ("quotaExceeded", "rateLimitExceeded", "RATE_LIMIT_EXCEEDED", "429")):
        save()
        print("YouTube says stop for now (daily quota or rate limit); the rest continues at the next run.")
        sys.stdout.flush()
        os._exit(0)


sys.excepthook = lambda t, v, tb: (_quota_stop(v), sys.__excepthook__(t, v, tb))


def spec(slug):
    p = os.path.join(ROOT, ".work", slug, "reels.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def talk_title(slug):
    n = (names.get(slug) or {}).get("name") or spec(slug).get("source_title") or slug
    se = series_of.get(slug, "")
    if se.startswith("Sundarakanda") and "Sundarakanda" not in n:
        n = f"{se.split(' · ')[0]} · {n}"                       # "Sundarakanda 2016 · Kallapura · Day 4"
    return f"{n} | reels"[:150]


def talk_desc(slug):
    sp = spec(slug)
    n = (names.get(slug) or {}).get("name") or slug
    d = f'Short reels cut from the talk "{sp.get("source_title") or n}"' + (f" by {sp['speaker']}" if sp.get("speaker") else "") + ". Watch them in order."
    if sp.get("source_url"):
        d += f" Full talk: {sp['source_url']}"
    return d[:4900]


# the playlists we want: key -> (title, description, [video ids in order])
plans = {}
for s in want:
    plans[s] = (talk_title(s), talk_desc(s), [v for _, v in talks[s]])
for se, sl in multi.items():
    if a.slug and not any(s in a.slug for s in sl):
        continue
    ids = [v for s in sl for _, v in talks[s]]
    plans["series:" + se] = (f"{se} | all reels"[:150], f"Every reel cut from the talks of {se}, in order. Watch one after another.", ids)

units = 0
yt = None
if a.apply:
    import youtube_upload as U
    yt = U.get_service()
    existing, tok = {}, None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
        units += 1
        existing.update({it["snippet"]["title"]: it["id"] for it in r["items"]})
        tok = r.get("nextPageToken")
        if not tok:
            break

created = added = pending = 0
for key, (title, desc, ids) in plans.items():
    led = ledger["playlists"].setdefault(key, {"id": None, "title": title, "added": []})
    if not a.apply:
        todo = [v for v in ids if v not in led["added"]]
        say(f"{key[:48]:48s} {'playlist exists' if led['id'] else 'will create playlist'}; {len(todo)} of {len(ids)} reels to add")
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
            created += 1
            save()
            say(f"created playlist: {title}")
    led["title"] = title
    have, tok = set(), None
    while not fresh:                      # a playlist made a moment ago is empty, and YouTube may not list it yet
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
        for _try in range(4):             # a just-made playlist can take a few seconds to be usable
            try:
                yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": led["id"], "resourceId": {"kind": "youtube#video", "videoId": v}}}).execute()
                units += 50
                added += 1
                led["added"].append(v)
                break
            except Exception as e:
                if _try < 3 and any(x in str(e) for x in ("404", "playlistNotFound", "backendError", "500", "503")):
                    time.sleep(4)
                    continue
                _quota_stop(e)
                say(f"  could not add {v} to {title}: {str(e)[:120]}")   # not ours, or deleted: report and carry on
                break
    save()

# ---- descriptions: a link to the talk's playlist (and the series') in every reel ------------------------------------
linked = dpend = 0
if not a.no_descriptions:
    url = lambda pid: f"https://www.youtube.com/playlist?list={pid}"
    todo = []
    for s in want:
        tl = (ledger["playlists"].get(s) or {}).get("id")
        if not tl:
            continue
        se = series_of.get(s, "")
        sl = (ledger["playlists"].get("series:" + se) or {}).get("id") if se in multi else None
        lines = [f"▶ More reels from this talk: {url(tl)}"] + ([f"▶ Every reel from {se}: {url(sl)}"] if sl else [])
        if se in multi and not sl:
            continue                       # wait until the series playlist exists, so each reel is edited only once
        todo += [(v, lines) for _, v in talks[s] if v not in ledger["described"]]
    if not a.apply:
        say(f"descriptions: {len(todo)} reels need a playlist link (each about 50 quota units)")
        dpend = len(todo)
    else:
        dunits = 0
        for i in range(0, len(todo), 50):
            batch = todo[i:i + 50]
            got = {it["id"]: it for it in yt.videos().list(part="snippet", id=",".join(v for v, _ in batch)).execute().get("items", [])}
            dunits += 1
            for v, lines in batch:
                it = got.get(v)
                if not it:
                    continue                # deleted or not ours
                sn = it["snippet"]
                d = sn.get("description", "")
                if "playlist?list=" in d:
                    ledger["described"].append(v)
                    continue
                if dunits + 50 > a.max_desc_units:
                    dpend += 1
                    continue
                parts = d.rstrip().split("\n\n")
                block = "\n".join(lines)
                if len(parts) > 1 and parts[-1].lstrip().startswith("#"):
                    parts.insert(len(parts) - 1, block)          # just above the hashtags
                else:
                    parts.append(block)
                new = "\n\n".join(parts)
                if len(new.encode("utf-8")) > 4900:
                    say(f"  skipped {v}: the description would be too long")
                    continue
                body = {"id": v, "snippet": {"title": sn["title"], "categoryId": sn["categoryId"], "description": new}}
                for k in ("tags", "defaultLanguage", "defaultAudioLanguage"):
                    if sn.get(k):
                        body["snippet"][k] = sn[k]
                try:
                    yt.videos().update(part="snippet", body=body).execute()
                    dunits += 50
                    linked += 1
                    ledger["described"].append(v)
                except Exception as e:
                    _quota_stop(e)
                    say(f"  could not update the description of {v}: {str(e)[:120]}")
            save()
        units += dunits

if a.apply:
    save()
    say(f"playlists: created {created}, added {added} reels, {pending} still to add; descriptions linked {linked}, {dpend} still to do (about {units} quota units used)")
else:
    say(f"\n{pending} playlist actions and {dpend} description updates to do (each about 50 quota units). Run with --apply to do them.")
