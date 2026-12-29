"""Read-only: transcribe the first few seconds after each candidate cut point, to see which word a cut starts on.
Check an END the same way by passing (end - seconds).
Usage: first_words.py <slug> <secs> <t1> [t2 ...]      (writes nothing)
Needs a recogniser: set "asr" in config.json (see .tools/asr_backend.py)."""
import os, sys, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
import numpy as np
from asr_backend import get_asr

slug, dur = sys.argv[1], float(sys.argv[2])
src = os.path.join(ROOT, ".sources", slug, "source.mp4")
m = get_asr()
for t in sys.argv[3:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", t, "-t", str(dur), "-i", src, "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).copy()
    print(t, "->", m.transcribe(y)["rnnt"], flush=True)
