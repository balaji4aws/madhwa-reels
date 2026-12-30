#!/usr/bin/env python3
"""Check a talk's reels for moments that were already used.

Usage:  python3 .work/dup_moments.py <slug> [--text-limit 0.45] [--overlap-limit 0.30]

For every reel in .work/<slug>/reels.json it looks for
  1. TIME overlap: another reel cut from the SAME source video (a talk used twice, under another slug) whose start-end
     range overlaps this one by more than --overlap-limit of the shorter reel;
  2. TEXT overlap: another reel anywhere on the channel whose subtitles share a large part of this reel's wording
     (shared 3-word phrases, scored 0 to 1), more than --text-limit.
It never changes anything. Exit code 1 when something is flagged, so a script can stop before building.
Use it right after the spec is written, before check_spec.py and the build.
"""
import argparse, glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser()
ap.add_argument("slug")
ap.add_argument("--text-limit", type=float, default=0.45)
ap.add_argument("--overlap-limit", type=float, default=0.30)
a = ap.parse_args()


def vid_of(url):
    m = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})", url or "")
    return m.group(1) if m else None


def shingles(subs):
    words = re.sub(r"[^a-z0-9 ]", " ", " ".join(s[0] if isinstance(s, list) else s for s in subs).lower()).split()
    return {" ".join(words[i:i + 3]) for i in range(len(words) - 2)}


def load(slug):
    p = os.path.join(ROOT, ".work", slug, "reels.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


me = load(a.slug)
if not me:
    sys.exit(f"No spec at .work/{a.slug}/reels.json")
my_vid = vid_of(me.get("source_url"))
others = {}
for p in glob.glob(os.path.join(ROOT, ".work", "*", "reels.json")):
    s = os.path.basename(os.path.dirname(p))
    if s != a.slug and s != "site_export":          # site_export holds the website copy of reels.json, not a spec
        d = load(s)
        if d and d.get("source_url") and all("subs" in x for x in d.get("reels", [])):
            others[s] = d

flags = 0
print(f"Checking {len(me['reels'])} reels of {a.slug} against {len(others)} other talks' specs")
for r in me["reels"]:
    mine = shingles(r["subs"])
    for s, d in others.items():
        same = my_vid and vid_of(d.get("source_url")) == my_vid
        for o in d["reels"]:
            if same:
                lo, hi = max(r["start"], o["start"]), min(r["end"], o["end"])
                short = min(r["end"] - r["start"], o["end"] - o["start"])
                if hi > lo and short > 0 and (hi - lo) / short > a.overlap_limit:
                    flags += 1
                    print(f"  SAME MOMENT  reel {r['num']:>02} ({r['start']:.0f}-{r['end']:.0f}s) overlaps {s} reel {o['num']:>02} ({o['start']:.0f}-{o['end']:.0f}s) by {(hi-lo)/short*100:.0f}%")
            theirs = shingles(o["subs"])
            if mine and theirs:
                score = len(mine & theirs) / min(len(mine), len(theirs))
                if score > a.text_limit:
                    flags += 1
                    print(f"  SAME WORDS   reel {r['num']:>02} '{r['title_lead']} {r['title_main']}' ~ {s} reel {o['num']:>02} '{o['title_lead']} {o['title_main']}' ({score:.2f})")
print("Nothing repeated." if not flags else f"{flags} possible repeat(s): check each; a repeated talk must give NEW moments.")
sys.exit(1 if flags else 0)
