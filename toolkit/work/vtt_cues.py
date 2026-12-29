#!/usr/bin/env python3
"""Print deduped YouTube caption cues (exact start seconds) in a window.
Usage: vtt_cues.py <slug> <start_s> <end_s> [lang=kn]"""
import os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
slug, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
lang = sys.argv[4] if len(sys.argv) > 4 else "kn"
CUE = re.compile(r"(\d\d):(\d\d):(\d\d)\.(\d+)\s*-->\s*(\d\d):(\d\d):(\d\d)\.(\d+)")
txt = open(os.path.join(ROOT, ".sources", slug, f"source.{lang}.vtt"), encoding="utf-8").read()
prev = None
for blk in txt.split("\n\n"):
    m = CUE.search(blk)
    if not m:
        continue
    s = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
    e = int(m[5]) * 3600 + int(m[6]) * 60 + int(m[7]) + int(m[8]) / 1000
    lines = [re.sub(r"<[^>]+>", "", l).strip() for l in blk.split("\n")[1:]]
    lines = [l for l in lines if l and "-->" not in l]
    if not lines or e - s < 0.05:
        continue
    t = lines[-1]
    if t != prev and a <= s <= b:
        print(f"{s:8.2f}  {t}")
    prev = t
