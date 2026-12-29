#!/usr/bin/env python3
"""Transcribe a whole talk into timed segments of about 10 seconds, cut at the quietest nearby point.

Usage: python3 .work/transcribe_talk.py <slug> [--dry-run]
Reads   .sources/<slug>/source.mp4
Writes  .work/<slug>/transcript_segments.json   [{"id","t0","t1","ctc","rnnt"}, ...]
        .work/<slug>/transcript_segments.md     readable, with [mm:ss] stamps (read this to pick moments)
--dry-run writes empty text (tests the chunking without a recogniser). The recogniser is chosen in config.json ("asr").
The text is machine output: names and verses are often wrong. Never put a guessed word on screen.
"""
import json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
import numpy as np

SR, TARGET, MIN_S, MAX_S = 16000, 10.0, 7.0, 13.0
slug = sys.argv[1]
dry = "--dry-run" in sys.argv
src = os.path.join(ROOT, ".sources", slug, "source.mp4")
out_dir = os.path.join(ROOT, ".work", slug)
os.makedirs(out_dir, exist_ok=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
y = np.frombuffer(raw, dtype=np.float32).copy()
total = len(y) / SR
hop = int(0.02 * SR)
env = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
cuts, t = [0.0], 0.0
while total - t > MAX_S:
    a, b = int((t + MIN_S) / 0.02), int((t + MAX_S) / 0.02)
    i = a + int(np.argmin(env[a:b]))
    t = i * 0.02
    cuts.append(t)
cuts.append(total)
asr = None if dry else __import__("asr_backend").get_asr()
segs = []
for n in range(len(cuts) - 1):
    t0, t1 = cuts[n], cuts[n + 1]
    r = {"ctc": "", "rnnt": ""} if asr is None else asr.transcribe(y[int(t0 * SR):int(t1 * SR)].copy())
    segs.append({"id": n, "t0": round(t0, 2), "t1": round(t1, 2), **r})
    print(f"{n + 1}/{len(cuts) - 1}", end="\r", flush=True)
json.dump(segs, open(os.path.join(out_dir, "transcript_segments.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(out_dir, "transcript_segments.md"), "w", encoding="utf-8") as f:
    f.write(f"# {slug}: machine transcript\n\n")
    for s in segs:
        m, sec = divmod(int(s["t0"]), 60)
        f.write(f"**[{m:02d}:{sec:02d}]** {s['rnnt']}\n\n")
print(f"\n{len(segs)} segments -> {out_dir}")
