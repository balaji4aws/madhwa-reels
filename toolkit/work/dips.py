#!/usr/bin/env python3
"""List every quiet dip (local minimum, >= N dB below the window peak) in a
window, so a cut can be placed between specific words.
Usage: dips.py <slug> <start_s> <end_s> [min_drop_db=18]
Output: quiet points as time(dB below the window's loudest point), e.g. 738.17(-30). A flat stretch of silence
is printed as one range, e.g. 3.45-4.16(-153, flat). Choose a cut point that is 18 dB or more down."""
import subprocess, sys
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np

slug, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
drop = float(sys.argv[4]) if len(sys.argv) > 4 else 18
src = os.path.join(ROOT, ".sources", slug, "source.mp4")
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", src, "-vn", "-ac", "1",
                      "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
y = np.frombuffer(raw, dtype=np.float32)
w, h = int(0.06 * 16000), int(0.01 * 16000)
db = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + w] ** 2)) + 1e-9) for i in range(0, len(y) - w, h)])
pk = db.max()
mins = [i for i in range(3, len(db) - 3) if db[i] == db[i - 3:i + 4].min() and db[i] - pk < -drop]
def _t(i):
    return a + (i * h + w / 2) / 16000
out, k = [], 0
while k < len(mins):
    m = k
    while m + 1 < len(mins) and mins[m + 1] == mins[m] + 1:
        m += 1
    if m - k >= 5:   # a flat stretch (silence): print it as one range
        out.append(f"{_t(mins[k]):.2f}-{_t(mins[m]):.2f}(-{abs(db[mins[k]:mins[m] + 1].mean() - pk):.0f}, flat)")
    else:
        out += [f"{_t(i):.2f}({db[i] - pk:.0f})" for i in mins[k:m + 1]]
    k = m + 1
print(", ".join(out))
