#!/usr/bin/env python3
"""Check that finished reels have a similar volume, and (optionally) fix the ones that do not.

Usage:
  python3 .work/loudness_check.py <slug> [NN ...] [--fix] [--target -14] [--force]
  python3 .work/loudness_check.py --report            every talk: median volume and the spread

What it measures: integrated loudness in LUFS (how loud the reel sounds overall) and the true peak in dBTP.
YouTube plays a loud reel DOWN to about -14 LUFS but does not turn a quiet one up, so the problem is a reel that is
QUIETER than the rest: viewers on a phone turn the volume up for one and get blasted by the next.
  WARN quiet   more than 1.5 LU below the target (default -14, so quieter than -15.5)
  WARN peak    true peak above +1.0 dBTP: a clear over that can crackle after YouTube's re-encode. (Most reels are
               mastered hot, with peaks between -1 and +1 dBTP; that is left alone.)
Loud reels are left alone.

--fix   re-encodes only the AUDIO of the flagged reels to the target (and a true peak of -1.5 dBTP) (two-pass loudnorm, picture copied untouched,
        original kept as <name>.before-loudness.mp4). A reel that is ALREADY UPLOADED is skipped: changing the local
        file does not change the video on YouTube. Add --force to fix it anyway (for example before a re-upload).
Exit code 1 when anything is flagged (and not fixed).
"""
import argparse, glob, json, os, re, shutil, statistics, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser()
ap.add_argument("slug", nargs="?")
ap.add_argument("nums", nargs="*", type=int)
ap.add_argument("--fix", action="store_true")
ap.add_argument("--force", action="store_true")
ap.add_argument("--report", action="store_true")
ap.add_argument("--target", type=float, default=-14.0)
a = ap.parse_args()


def measure(f):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    t = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", t)
    p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", t)
    return (float(i[1]) if i else None), (float(p[1]) if p else None)


def uploaded(slug):
    p = os.path.join(ROOT, ".upload", "upload_log.tsv")
    out = set()
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            q = line.rstrip("\n").split("\t")
            if len(q) >= 3 and q[0] == slug:
                out.add(int(q[1]))
    return out


def fix(f):
    pass1 = subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", f"loudnorm=I={a.target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pass1.stderr, re.S)
    if not m:
        return False
    j = json.loads(m.group(0))
    af = (f"loudnorm=I={a.target}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    tmp = f + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", tmp])
    if r.returncode != 0:
        return False
    shutil.copy2(f, f.replace(".mp4", ".before-loudness.mp4"))
    os.replace(tmp, f)
    return True


if a.report:
    by = {}
    for f in sorted(glob.glob(os.path.join(ROOT, ".reels", "*", "*.mp4"))):
        if "before-loudness" in f:
            continue
        i, p = measure(f)
        if i is not None:
            by.setdefault(os.path.basename(os.path.dirname(f)), []).append(i)
    allv = [x for v in by.values() for x in v]
    print(f"{len(allv)} reels: median {statistics.median(allv):.1f} LUFS, lowest {min(allv):.1f}, highest {max(allv):.1f}, spread (stdev) {statistics.pstdev(allv):.1f}")
    for k, v in sorted(by.items(), key=lambda kv: statistics.median(kv[1])):
        flag = "  <- quiet" if statistics.median(v) < a.target - 1.5 else ""
        print(f"  {k:40s} median {statistics.median(v):6.1f}  ({min(v):.1f} to {max(v):.1f}){flag}")
    sys.exit(0)

if not a.slug:
    ap.error("give a slug, or use --report")
files = sorted(glob.glob(os.path.join(ROOT, ".reels", a.slug, f"{a.slug}_*.mp4")))
files = [f for f in files if "before-loudness" not in f]
if a.nums:
    files = [f for f in files if int(re.search(r"_(\d\d)_", os.path.basename(f))[1]) in a.nums]
up = uploaded(a.slug)
flagged = 0
for f in files:
    n = int(re.search(r"_(\d\d)_", os.path.basename(f))[1])
    i, p = measure(f)
    why = []
    if i is None:
        print(f"  ??   {n:02d}  could not measure")
        continue
    if i < a.target - 1.5:
        why.append(f"quiet ({i:.1f} LUFS, target {a.target:.0f})")
    if p is not None and p > 1.0:
        why.append(f"peak {p:.1f} dBTP")
    line = f"  {'WARN' if why else 'ok  '} {n:02d}  {i:6.1f} LUFS  peak {p if p is not None else float('nan'):5.1f}  " + "; ".join(why)
    if why and a.fix:
        if n in up and not a.force:
            line += "  [already uploaded: not changed; use --force before a re-upload]"
            flagged += 1
        else:
            ok = fix(f)
            i2, p2 = measure(f) if ok else (None, None)
            line += f"  -> fixed to {i2:.1f} LUFS (original kept)" if ok and i2 is not None else "  -> fix FAILED"
            flagged += 0 if ok else 1
    elif why:
        flagged += 1
    print(line)
print("All reels are at a similar volume." if not flagged else f"{flagged} reel(s) flagged.")
sys.exit(1 if flagged else 0)
