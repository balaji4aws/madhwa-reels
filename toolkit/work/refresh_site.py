#!/usr/bin/env python3
"""Daily refresh: see which reels went public, pull fresh numbers, rebuild the pages, back up, push, and warn.

Usage:  python3 .work/refresh_site.py [--no-push] [--dry-run] [--min-days 3] [--only-problems]

Steps (each one reports what it did; a failed step is reported and the rest carry on):
  1. channel numbers   .work/channel_stats.py  -> .work/channel_stats_all.txt  (kept if the pull fails)
  2. public status     .work/sources_sync_public.py  (rows that went public lose the "goes live" wording)
  3. rebuild           .work/build_sources_graph.py  (library, explorer, talk pages, sitemap files)
  4. stuck uploads     .work/check_processing.py
  5. queue runway      how many days of scheduled reels are left; WARNS below --min-days (default 3)
  6. backup            scripts/backup.py
  7. publish           git commit + push of docs/, toolkit/ and README.md when they changed (skipped with --no-push)

Prints a short report. Lines starting with WARN need a person. Exit code 1 when there is any WARN.
It never uploads, schedules, deletes or edits videos.
"""
import argparse, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
UPV = os.path.join(ROOT, ".upload", ".venv", "bin", "python")
UP = UPV if os.path.exists(UPV) else sys.executable        # the environment that has the Google libraries

ap = argparse.ArgumentParser()
ap.add_argument("--no-push", action="store_true")
ap.add_argument("--dry-run", action="store_true", help="only report: no stats pull, no rebuild, no commit")
ap.add_argument("--min-days", type=float, default=3.0)
ap.add_argument("--only-problems", action="store_true", help="print nothing unless there is a WARN (for a scheduled job)")
a = ap.parse_args()

report, warns = [], []


def say(m):
    report.append(m)


def warn(m):
    warns.append(m)
    report.append("WARN: " + m)


def run(cmd, **kw):
    env = {**os.environ, "M16_NONINTERACTIVE": "1"}      # never open a browser and wait: say "sign-in expired" instead
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, env=env, **kw)


def tail(r, n=3):
    return " | ".join([l for l in (r.stdout + r.stderr).strip().splitlines() if l.strip()][-n:])


# ---- 1. numbers -----------------------------------------------------------------------------------------------
stats = os.path.join(ROOT, ".work", "channel_stats_all.txt")
if a.dry_run:
    say("numbers: skipped (dry run)")
elif os.path.exists(os.path.join(ROOT, ".work", "channel_stats.py")):
    r = run([UP, os.path.join(ROOT, ".work", "channel_stats.py"), "2026-10-01"])
    if r.returncode == 0 and len(r.stdout.strip().splitlines()) > 20:
        open(stats, "w", encoding="utf-8").write(r.stdout)
        say(f"numbers: refreshed ({len(r.stdout.strip().splitlines())} lines)")
    else:
        warn("could not refresh the channel numbers (kept the old file): " + tail(r))
else:
    say("numbers: channel_stats.py not installed, skipped")

# ---- 2. which reels are public now ---------------------------------------------------------------------------------
sp = os.path.join(ROOT, ".work", "sources_sync_public.py")
if a.dry_run or not os.path.exists(sp):
    say("public status: skipped")
else:
    r = run([UP, sp])
    if r.returncode == 0:
        say("public status: " + (tail(r, 2) or "ok"))
    else:
        warn("could not sync which reels are public: " + tail(r))

# ---- 2b. reels that vanished or cannot be embedded -----------------------------------------------------------------
rh = os.path.join(ROOT, ".work", "reel_health.py")
if os.path.exists(rh) and not a.dry_run:
    r = run([UP, rh, "--quiet"])
    if r.returncode == 0:
        say("reel health: all public reels are public and playable")
    else:
        for line in (r.stdout or "").splitlines()[1:]:
            if line.strip():
                warn("reel health: " + line.strip())
        if not (r.stdout or "").strip():
            warn("could not check the reels on YouTube: " + tail(r))

# ---- 3. rebuild --------------------------------------------------------------------------------------------------
bg = os.path.join(ROOT, ".work", "build_sources_graph.py")
if a.dry_run:
    say("rebuild: skipped (dry run)")
else:
    r = run([sys.executable, bg])
    if r.returncode == 0:
        say("rebuild: " + tail(r, 1))
    else:
        warn("the rebuild failed: " + tail(r))

# ---- 3b. copy the website folder to the website, when a deploy command is configured -------------------------------
try:
    from project_config import cfg as _cfg
    _deploy = (_cfg.get("site") or {}).get("deploy_command", "")
except Exception:
    _deploy = ""
if _deploy and not a.dry_run:
    r = subprocess.run(_deploy, shell=True, cwd=ROOT, text=True, capture_output=True, env={**os.environ, "M16_EXPORT_DIR": os.path.join(ROOT, ".work", "site_export")})
    if r.returncode == 0:
        say("website: copied (site.deploy_command)")
    else:
        warn("copying the website failed (site.deploy_command): " + tail(r))
elif not _deploy:
    say("website: no deploy command set (config.json site.deploy_command); the folder .work/site_export/ is ready to copy")

# ---- 4. stuck uploads ---------------------------------------------------------------------------------------------
cp = os.path.join(ROOT, ".work", "check_processing.py")
if os.path.exists(cp) and not a.dry_run:
    r = run([UP, cp])
    stuck = [l for l in r.stdout.splitlines() if l.startswith("STUCK")]
    # a live-stream placeholder is not a reel
    stuck = [l for l in stuck if "Live Stream" not in l]
    if r.returncode != 0 and not stuck and "checked" not in r.stdout:
        warn("could not check for stuck uploads: " + tail(r))
    elif stuck:
        for l in stuck:
            warn("stuck upload: " + l[6:])
    else:
        say("stuck uploads: none")

# ---- 5. queue runway ---------------------------------------------------------------------------------------------
try:
    from project_config import tz
    now = datetime.now(tz())
except Exception:
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
doc = open(os.path.join(ROOT, "docs", "records", "SOURCES.md"), encoding="utf-8").read()
m = re.search(r"Scheduled through \*\*(\d{4}-\d\d-\d\d), (\d+) ([AP])M", doc)
if m:
    h = int(m.group(2)) % 12 + (12 if m.group(3) == "P" else 0)
    last = datetime.strptime(m.group(1), "%Y-%m-%d").replace(hour=h, tzinfo=now.tzinfo)
    days = (last - now).total_seconds() / 86400
    if days < a.min_days:
        warn(f"only {max(days, 0):.1f} days of reels are scheduled (through {m.group(1)}). Make the next talk now; the queue ran dry once before.")
    else:
        say(f"queue: scheduled through {m.group(1)} ({days:.0f} days left)")
else:
    warn("could not read 'Scheduled through' from docs/records/SOURCES.md")

# ---- 5b. playlists: one per talk, new reels added (a few dozen a day until the backlog is done) ----------------------
pl = os.path.join(ROOT, ".work", "playlists.py")
if os.path.exists(pl) and not a.dry_run:
    r = run([UP, pl, "--apply", "--max-units", "2000", "--max-desc-units", "2000", "--quiet"])
    if r.returncode == 0:
        say("playlists: " + (tail(r, 1) or "up to date"))
    else:
        warn("playlists could not be updated: " + tail(r))

# ---- 6. backup ---------------------------------------------------------------------------------------------------
bk = os.path.join(ROOT, "scripts", "backup.py")
if os.path.exists(bk) and not a.dry_run:
    r = run([sys.executable, bk, "--quiet"])
    if r.returncode == 0:
        say("backup: ok")
    else:
        warn("backup failed: " + tail(r))

# ---- 7. publish --------------------------------------------------------------------------------------------------
if a.dry_run or a.no_push:
    say("publish: skipped")
elif os.path.isdir(os.path.join(ROOT, ".git")):
    run(["git", "add", "docs", "toolkit", "README.md"])
    st = run(["git", "status", "--porcelain", "--", "docs", "toolkit", "README.md"]).stdout.strip()
    if not st:
        say("publish: nothing changed")
    else:
        r = run(["git", "commit", "-q", "-m", f"Refresh pages and numbers ({now:%Y-%m-%d})"])
        if r.returncode != 0:
            warn("could not commit: " + tail(r))
        else:
            r = run(["git", "push", "-q", "origin", "main"])
            if r.returncode == 0:
                say("publish: pushed to GitHub")
            else:
                warn("could not push to GitHub (is the sign-in still valid?): " + tail(r))

if warns or not a.only_problems:
    print(f"Madhwa reels refresh, {now:%Y-%m-%d %H:%M %Z}")
    print("\n".join(report))
sys.exit(1 if warns else 0)
