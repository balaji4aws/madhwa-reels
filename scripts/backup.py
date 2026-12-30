#!/usr/bin/env python3
"""Back up the small, irreplaceable local files: reel specs, upload log, schedule record, your settings, captions.

Everything git ignores but you cannot recreate. Videos are NOT included (finished reels can be rebuilt from the specs
and the downloaded talks; the talks can be downloaded again). Login files are NEVER included.

Usage:
  python3 scripts/backup.py                    make a backup zip (skipped if nothing changed since the last one)
  python3 scripts/backup.py --dest DIR         where to put it (default: config.json "backup.dir", else ~/madhwa-reels-backup)
  python3 scripts/backup.py --keep 14          how many zips to keep (default 14)
  python3 scripts/backup.py --list             list the backups
  python3 scripts/backup.py --verify FILE.zip  check a backup is readable and has no login files
  python3 scripts/backup.py --restore FILE.zip put the files back (never overwrites a file unless you add --force)

Put DIR somewhere that is itself copied off this computer (a cloud-synced folder, an external drive) or copy the zip
there now and then. A backup on the same disk does not survive the disk.
"""
import argparse, hashlib, json, os, sys, time, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".tools"))

SKIP_EXT = {".mp4", ".mov", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".png", ".jpg", ".jpeg", ".gif", ".pyc", ".ttf", ".otf", ".pt", ".onnx", ".safetensors"}
SKIP_DIRS = {"__pycache__", ".venv", "venv", "node_modules", ".git", "fonts"}
SECRET_NAMES = ("client_secret", "token.json", "cookies", ".env", "id_rsa", "credentials")
KEEP_ICONS = {"watermark.png", "channel_icon.jpg"}


def candidates():
    """(absolute path, archive name) for every file worth keeping."""
    out = []

    def walk(rel, only_ext=None, only_names=None):
        base = os.path.join(ROOT, rel)
        if os.path.isfile(base):
            out.append((base, rel))
            return
        for d, dirs, files in os.walk(base):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for f in files:
                p = os.path.join(d, f)
                ext = os.path.splitext(f)[1].lower()
                if only_names is not None and f not in only_names:
                    continue
                if only_ext is not None and ext not in only_ext:
                    continue
                if only_ext is None and only_names is None and (ext in SKIP_EXT or os.path.getsize(p) > 25_000_000):
                    continue
                out.append((p, os.path.relpath(p, ROOT)))

    walk(".work")                                            # specs, transcripts, shortlists, helper scripts
    walk(".tools")                                           # the local copy of the build and check scripts
    walk(".assets", only_ext={".py", ".json"})
    walk(".assets", only_names=KEEP_ICONS)
    for f in ("upload_log.tsv", "schedule_ledger.json", "SETUP.md"):
        if os.path.exists(os.path.join(ROOT, ".upload", f)):
            out.append((os.path.join(ROOT, ".upload", f), os.path.join(".upload", f)))
    for f in ("upload_batch.py", "youtube_upload.py"):
        if os.path.exists(os.path.join(ROOT, ".upload", f)):
            out.append((os.path.join(ROOT, ".upload", f), os.path.join(".upload", f)))
    if os.path.exists(os.path.join(ROOT, "config.json")):
        out.append((os.path.join(ROOT, "config.json"), "config.json"))
    walk(".sources", only_ext={".vtt", ".url"})              # downloaded captions and where each talk came from
    # never anything that looks like a login
    return [(p, a) for p, a in out if not any(s in os.path.basename(p).lower() for s in SECRET_NAMES)]


def default_dest():
    try:
        from project_config import cfg
        d = (cfg.get("backup") or {}).get("dir")
        if d:
            return os.path.expanduser(d)
    except Exception:
        pass
    return os.path.expanduser("~/madhwa-reels-backup")


def digest(files):
    h = hashlib.sha256()
    for p, a in sorted(files, key=lambda x: x[1]):
        st = os.stat(p)
        h.update(f"{a}|{st.st_size}|{int(st.st_mtime)}\n".encode())
    return h.hexdigest()


def listing(dest):
    return sorted(f for f in os.listdir(dest) if f.startswith("madhwa-reels-backup-") and f.endswith(".zip")) if os.path.isdir(dest) else []


def verify(path):
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        names = z.namelist()
    secrets = [n for n in names if any(s in os.path.basename(n).lower() for s in SECRET_NAMES)]
    return bad, names, secrets


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest")
    ap.add_argument("--keep", type=int, default=14)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--verify", metavar="ZIP")
    ap.add_argument("--restore", metavar="ZIP")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    say = (lambda *x: None) if a.quiet else print
    dest = os.path.expanduser(a.dest) if a.dest else default_dest()

    if a.list:
        for f in listing(dest):
            print(f"{os.path.getsize(os.path.join(dest, f)) // 1024:>7} KB  {f}")
        if not listing(dest):
            print("no backups in", dest)
        return
    if a.verify:
        bad, names, secrets = verify(a.verify)
        print(f"{len(names)} files; first bad file: {bad or 'none'}; login files inside: {secrets or 'none'}")
        sys.exit(1 if bad or secrets else 0)
    if a.restore:
        bad, names, secrets = verify(a.restore)
        if bad or secrets:
            sys.exit(f"Refusing: damaged file ({bad}) or contains login files ({secrets}).")
        put = skipped = 0
        with zipfile.ZipFile(a.restore) as z:
            for n in names:
                if n == "BACKUP_INFO.txt":
                    continue
                t = os.path.join(ROOT, n)
                if os.path.realpath(t).startswith(ROOT + os.sep) is False:
                    continue
                if os.path.exists(t) and not a.force:
                    skipped += 1
                    continue
                os.makedirs(os.path.dirname(t), exist_ok=True)
                with z.open(n) as src, open(t, "wb") as dst:
                    dst.write(src.read())
                put += 1
        print(f"restored {put} files, left {skipped} existing files alone (add --force to overwrite)")
        return

    files = candidates()
    d = digest(files)
    os.makedirs(dest, exist_ok=True)
    marker = os.path.join(dest, ".last_digest")
    if os.path.exists(marker) and open(marker).read().strip() == d:
        say("Nothing changed since the last backup; skipped.")
        return
    name = time.strftime("madhwa-reels-backup-%Y%m%d-%H%M%S.zip")
    out = os.path.join(dest, name)
    tmp = out + ".part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for p, arc in files:
            z.write(p, arc)
        z.writestr("BACKUP_INFO.txt", f"made {time.strftime('%Y-%m-%d %H:%M:%S')}\nfiles {len(files)}\nrestore: python3 scripts/backup.py --restore <this zip>\n")
    os.replace(tmp, out)
    bad, names, secrets = verify(out)
    if bad or secrets:
        os.remove(out)
        sys.exit(f"Backup failed its own check (bad: {bad}, login files: {secrets}); removed.")
    open(marker, "w").write(d)
    for old in listing(dest)[:-a.keep]:
        os.remove(os.path.join(dest, old))
    say(f"Backed up {len(files)} files ({os.path.getsize(out) // 1024} KB) to {out}")
    say("Keep a copy off this computer too (cloud-synced folder or external drive).")


if __name__ == "__main__":
    main()
