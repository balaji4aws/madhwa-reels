#!/usr/bin/env python3
"""Find the quietest 80 ms point near a cut, for speakers who never pause.
Usage: quiet_dip.py <slug> <time_s> [before_s=1.5] [after_s=0.4]
Prints the time of the quietest dip in [time-before, time+after] and its
level vs the window's loudest, so a cut can land between words."""
import subprocess, sys
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np

slug, t = sys.argv[1], float(sys.argv[2])
before = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
after = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
src = os.path.join(ROOT, ".sources", slug, "source.mp4")
a = max(0, t - before)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(before + after), "-i", src,
                      "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
y = np.frombuffer(raw, dtype=np.float32)
w = int(0.08 * 16000)
hop = int(0.01 * 16000)
rms = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, hop)])
db = 20 * np.log10(rms + 1e-9)
i = int(np.argmin(db))
print(f"{a + (i * hop + w / 2) / 16000:.2f}  dip {db[i] - db.max():.1f} dB below peak")
