#!/usr/bin/env python3
"""The second half of a talk, in one command: check the spec, build, check, (optionally) upload, read the schedule back,
and update the records.   Run it AFTER the shortlist is approved and .work/<slug>/reels.json is written.

Usage:
  python3 .work/finish_talk.py <slug> [NN ...] [--upload none|review|all] [--skip-build] [--ignore-dups]

  --upload none    (default) build and check only, then stop. Nothing leaves this computer.
  --upload review  upload reel 1 only (scheduled, private until its slot) so the owner can look at it first; stop.
                   Use this for a new speaker, camera or look.
  --upload all     upload every reel that is not already in the upload log; then read the schedule back.
  NN ...           only these reel numbers (default: every reel in the spec)
  --skip-build     do not rebuild; just check what is already built
  --ignore-dups    go on even when dup_moments.py flags a repeated moment

Steps, stopping at the first FAIL:
  1 dup_moments   2 check_spec   3 build (reel_builder)   4 check_slug (size, length, spelling, endings, glitches)
  5 frame sheet   (.work/<slug>/built_frames.png: LOOK at it)
  6 upload        (only with --upload)   7 read the schedule back live and check each video finished processing
  8 sources_add   (adds the rows to docs/records/SOURCES.md, the type tags, rebuilds the pages, backs up)
It never deletes or replaces a video, and never publishes at once: uploads are always scheduled.
"""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
PY = sys.executable
UPV = os.path.join(ROOT, ".upload", ".venv", "bin", "python")
UP = UPV if os.path.exists(UPV) else PY

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("slug")
ap.add_argument("nums", nargs="*", type=int)
ap.add_argument("--upload", choices=["none", "review", "all"], default="none")
ap.add_argument("--skip-build", action="store_true")
ap.add_argument("--ignore-dups", action="store_true")
a = ap.parse_args()
slug = a.slug
spec_p = os.path.join(ROOT, ".work", slug, "reels.json")
if not os.path.exists(spec_p):
    sys.exit(f"No spec at .work/{slug}/reels.json. Write it from the approved shortlist first (docs/guides/BUILD_GUIDE.md, section 5).")
spec = json.load(open(spec_p, encoding="utf-8"))
nums = a.nums or [int(r["num"]) for r in spec["reels"]]
ns = [str(n) for n in nums]


def step(title, cmd, cwd=ROOT, allow_fail=False, show=12):
    print(f"\n== {title}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    for line in out[-show:]:
        print("   " + line)
    if r.returncode != 0 and not allow_fail:
        sys.exit(f"\nSTOPPED at: {title}. Fix what is shown above and run this again.")
    return r


# 1. repeated moments
r = step("1. Repeated moments", [PY, os.path.join(HERE, "dup_moments.py"), slug], allow_fail=True, show=20)
if r.returncode != 0 and not a.ignore_dups:
    sys.exit("\nSTOPPED: a moment looks repeated. Change the pick, or run again with --ignore-dups if it is fine.")

# 2. spec
step("2. Check the spec", [PY, os.path.join(ROOT, ".tools", "check_spec.py"), slug] + ns, show=25)

# 3. build
if a.skip_build:
    print("\n== 3. Build: skipped (--skip-build)")
else:
    step("3. Build", [PY, os.path.join(ROOT, ".tools", "reel_builder.py"), slug] + ns, show=len(ns) + 4)

# 4. checks
step("4. Check the finished reels", [PY, os.path.join(ROOT, ".tools", "check_slug.py"), slug] + ns, show=len(ns) + 4)

# 4b. volume: quiet reels are flagged (they never reach the upload step unnoticed)
lc = os.path.join(HERE, "loudness_check.py")
if os.path.exists(lc):
    step("4b. Volume of the finished reels", [PY, lc, slug] + ns, allow_fail=True, show=len(ns) + 2)
    print("   (a WARN is advice: fix a quiet reel with  loudness_check.py " + slug + " NN --fix  before uploading it)")

# 5. frame sheet
files = []
for n in nums:
    files += sorted(glob.glob(os.path.join(ROOT, ".reels", slug, f"{slug}_{n:02d}_*.mp4")))
sheet = os.path.join(ROOT, ".work", slug, "built_frames.png")
if files:
    subprocess.run([PY, os.path.join(ROOT, ".tools", "frame_sheet.py"), sheet] + [f"{f}@8" for f in files], capture_output=True)
    print(f"\n== 5. Frame sheet: {sheet}\n   LOOK at it: title, subtitle, watermark, the speaker's face, nothing overlapping.")

if a.upload == "none":
    print("\nDONE: built and checked. Nothing was uploaded. Next: look at the frame sheet, then run again with --upload review (new speaker or look) or --upload all.")
    sys.exit(0)

# 6. upload
log_p = os.path.join(ROOT, ".upload", "upload_log.tsv")
done = set()
if os.path.exists(log_p):
    for line in open(log_p, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[0] == slug:
            done.add(int(p[1]))
todo = [n for n in nums if n not in done]
if a.upload == "review":
    todo = todo[:1]
if not todo:
    print("\n== 6. Upload: every reel is already in the upload log; nothing to upload.")
else:
    step(f"6. Upload reel(s) {todo} (scheduled, one per slot)", [PY, os.path.join(ROOT, ".upload", "upload_batch.py"), slug] + [str(n) for n in todo], show=len(todo) + 6)

# 7. read back live
new_ids = []
for line in open(log_p, encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 4 and p[0] == slug and int(p[1]) in todo:
        new_ids.append((int(p[1]), p[2], p[3]))
r = step("7. Read the schedule back from YouTube", [UP, os.path.join(HERE, "list_sched.py")], allow_fail=True, show=0)
missing = [f"reel {n} ({v})" for n, v, w in new_ids if v not in r.stdout]
for n, v, w in new_ids:
    print(f"   reel {n:02d}  {v}  {'scheduled for ' + w if v in r.stdout else 'NOT FOUND in the live schedule'}")
if missing:
    print("   WARN: not seen in the live schedule: " + ", ".join(missing) + " (YouTube can lag a few minutes; run list_sched.py again before saying it is scheduled)")
cp = os.path.join(HERE, "check_processing.py")
if os.path.exists(cp):
    r2 = step("   Finished processing?", [UP, cp], allow_fail=True, show=6)

# 7b. the talk's YouTube playlist (created if needed; failures only warn)
pl = os.path.join(HERE, "playlists.py")
if os.path.exists(pl) and new_ids:
    step("7b. Add to the talk's playlist", [UP, pl, "--apply", "--slug", slug], allow_fail=True, show=4)

# 8. records (only once every reel of the talk is uploaded, because sources_add skips a talk that already has rows)
if set(int(r["num"]) for r in spec["reels"]) <= (done | set(todo)):
    step("8. Records (SOURCES.md, type tags, pages, backup)", [PY, os.path.join(HERE, "sources_add.py"), slug], allow_fail=True, show=6)
else:
    print("\n== 8. Records: not yet. SOURCES.md is updated once every reel of this talk is uploaded.")
print(f"\nDONE. {len(new_ids)} reel(s) uploaded for {slug}." + (" This was the review reel: have the owner look at it in Studio, then run again with --upload all." if a.upload == "review" else ""))
print("Not pushed to GitHub: commit docs/ and push when you are ready (the daily refresh also does it).")
