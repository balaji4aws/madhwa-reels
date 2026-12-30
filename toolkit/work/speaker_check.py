#!/usr/bin/env python3
"""Warn when a new talk looks different from the earlier talks, or names a speaker you have not credited before.
Catches the Day 5 case: the man on screen looked unlike Days 1 to 4 of the same series.

Usage:  python3 .work/speaker_check.py <slug> [--series-prefix kallapura-sundarakanda-day] [--rebuild]

Two checks (both only WARN; they never decide who the speaker is. A person confirms, never guess a name):
  1. Look: a small picture fingerprint (colours and layout of 8 frames across the talk) is compared with every other
     talk in .sources/. It notices a changed camera, stage or colours; it cannot recognise a face, so a different person
     on the same stage can pass. The frame sheet from new_talk.py is the real check. The closest talks are listed. For talks of the same series (shared slug prefix) it warns when
     this talk is much further from them than they are from each other.
  2. Name: the video title (.work/<slug>/talk.json from new_talk.py) is checked against the speakers already
     credited on reels (read from the reels' caption files). If no known speaker is named, it says so.
Fingerprints are cached in .work/<slug>/signature.json. Needs numpy and ffmpeg.
"""
import argparse, glob, json, os, re, statistics, subprocess, sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser()
ap.add_argument("slug")
ap.add_argument("--series-prefix")
ap.add_argument("--rebuild", action="store_true")
a = ap.parse_args()
W, H = 60, 36


def duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def frame(p, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.1f}", "-i", p, "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) != W * H * 3:
        return None
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3).astype(np.float32) / 255


def signature(slug):
    cache = os.path.join(ROOT, ".work", slug, "signature.json")
    src = os.path.join(ROOT, ".sources", slug, "source.mp4")
    if os.path.exists(cache) and not a.rebuild:
        return np.array(json.load(open(cache)))
    if not os.path.exists(src):
        return None
    d = duration(src)
    if d < 30:
        return None
    fs = [f for f in (frame(src, d * x) for x in (0.08, 0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92)) if f is not None]
    if not fs:
        return None
    m = np.mean(fs, axis=0)                                           # the usual picture: fixed background and speaker position
    cols = []
    for ch in range(3):                                               # colour histograms of every frame, averaged
        hs = [np.histogram(f[:, :, ch], bins=8, range=(0, 1))[0] / f[:, :, ch].size for f in fs]
        cols.append(np.mean(hs, axis=0))
    layout = m.reshape(6, 6, 6, 10, 3).mean(axis=(1, 3)).ravel()       # 6x6 coarse layout of the mean picture
    sig = np.concatenate([np.concatenate(cols) * 2.0, layout])
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    json.dump(sig.tolist(), open(cache, "w"))
    return sig


def dist(x, y):
    return float(np.abs(x - y).mean() * 100)


mine = signature(a.slug)
if mine is None:
    sys.exit("No source video for " + a.slug + " (.sources/" + a.slug + "/source.mp4).")
others = {}
for d in sorted(glob.glob(os.path.join(ROOT, ".sources", "*", "source.mp4"))):
    s = os.path.basename(os.path.dirname(d))
    if s == a.slug:
        continue
    sg = signature(s)
    if sg is not None:
        others[s] = sg
ds = sorted((dist(mine, v), k) for k, v in others.items())
print(f"Look check for {a.slug} against {len(others)} earlier talks")
print("  closest: " + ", ".join(f"{k} ({d:.1f})" for d, k in ds[:4]))

prefix = a.series_prefix or re.sub(r"\d+$", "", a.slug)
fam = [k for k in others if k.startswith(prefix) and prefix]
warns = []
if len(fam) >= 2:
    pair = [dist(others[x], others[y]) for i, x in enumerate(fam) for y in fam[i + 1:]]
    spread = statistics.median(pair)
    mind = min(dist(mine, others[k]) for k in fam)
    typical = statistics.median(dist(mine, others[k]) for k in fam)
    print(f"  same series ({len(fam)} earlier talks): they differ from each other by {spread:.1f} (typical); this one differs by {typical:.1f} (closest {mind:.1f})")
    if typical > max(spread * 1.6, spread + 2.0):
        warns.append(f"This talk looks different from the earlier talks of its series ({typical:.1f} vs the usual {spread:.1f}). Look at the frame sheet and confirm the speaker with the owner before crediting anyone.")
elif ds and ds[0][0] > 12:
    warns.append(f"This talk does not look like any earlier talk (closest distance {ds[0][0]:.1f}). It may be a new speaker, camera or venue: show the owner the frames first.")
else:
    print("  (no earlier talks in the same series to compare)")

# ---- the name check ----------------------------------------------------------------------------------------------
known = {}
for f in glob.glob(os.path.join(ROOT, ".reels", "*", "*.caption.txt")):
    t = open(f, encoding="utf-8").read()
    for m in re.finditer(r" by ((?:Vid\.|Dr\.|Sri|Shri|Pt\.)?\s?[A-Z][\w.' -]{3,60}?)(?: \(|\.\s+Full talk)", t):
        known[m.group(1).strip()] = known.get(m.group(1).strip(), 0) + 1
info_p = os.path.join(ROOT, ".work", a.slug, "talk.json")
title = json.load(open(info_p, encoding="utf-8")).get("title", "") if os.path.exists(info_p) else ""
if title:
    words = set(re.sub(r"[^a-z ]", " ", title.lower()).split())
    hits = [n for n in known if any(len(w) > 4 and w not in ("sundarakanda",) and w in words for w in re.sub(r"[^a-z ]", " ", n.lower()).split())]
    print(f"Name check: video title is '{title}'")
    if hits:
        print("  it names a speaker already credited on the channel: " + "; ".join(sorted(set(hits))[:3]) + ". Still confirm it is the person on screen.")
    else:
        warns.append("No speaker the channel has credited before is named in the title. A new speaker: confirm the full name and honorific from the publisher, and show the owner a first reel before making the rest.")
else:
    print("Name check: no title saved (run new_talk.py first).")
for w in warns:
    print("WARN: " + w)
if not warns:
    print("Nothing unusual. A person still confirms the speaker from the frames.")
sys.exit(1 if warns else 0)
