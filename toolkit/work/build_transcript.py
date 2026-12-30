#!/usr/bin/env python3
"""Merge Kannada + English YouTube auto-captions into one reading transcript:
  **[MM:SS]** <kannada>   then optional  _EN:_ <english overlapping that cue>
Usage: build_transcript.py <slug> <source_title>
Writes .work/<slug>/transcript.md
"""
import os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
slug, title = sys.argv[1], sys.argv[2]
SRC = os.path.join(ROOT, ".sources", slug)
OUTDIR = os.path.join(ROOT, ".work", slug)
os.makedirs(OUTDIR, exist_ok=True)
CUE = re.compile(r"(\d\d):(\d\d):(\d\d)\.(\d+)\s*-->\s*(\d\d):(\d\d):(\d\d)\.(\d+)")


def parse(path):
    if not os.path.exists(path):
        return []  # a missing caption file (for example no English) is fine
    txt = open(path, encoding="utf-8").read()
    cues = []
    for b in txt.split("\n\n"):
        m = CUE.search(b)
        if not m:
            continue
        s = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        e = int(m[5]) * 3600 + int(m[6]) * 60 + int(m[7]) + int(m[8]) / 1000
        lines = [re.sub(r"<[^>]+>", "", l).strip() for l in b.split("\n")[1:]]
        lines = [l for l in lines if l and "-->" not in l]
        if not lines or e - s < 0.05:
            continue
        cues.append((s, e, lines[-1]))
    out, prev = [], None
    for s, e, t in cues:
        if t != prev:
            out.append((s, e, t))
        prev = t
    return out


kn = parse(os.path.join(SRC, "source.kn.vtt"))
en = parse(os.path.join(SRC, "source.en.vtt"))


def en_for(a, b):
    out = []
    for s, e, t in en:
        if s < b and e > a and (not out or out[-1] != t):
            out.append(t)
    return " ".join(out).strip()


lines = [f"# {title} - YouTube captions (Kannada, with English where available)", ""]
for s, e, t in kn:
    lines.append(f"**[{int(s)//60:02d}:{int(s)%60:02d}]** {t}  ")
    ent = en_for(s, e)
    if ent:
        lines.append(f"_EN:_ {ent}")
    lines.append("")
out = os.path.join(OUTDIR, "transcript.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(f"wrote {out}  ({len(kn)} kn cues, {len(en)} en cues)")
