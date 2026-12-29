#!/usr/bin/env python3
"""Set up the working folders from this repository (run once, from the repository folder).

  python3 scripts/install.py [--fonts] [--venv] [--force]

* copies toolkit/tools -> .tools, toolkit/upload -> .upload, toolkit/assets -> .assets, toolkit/work -> .work
  (existing files are kept unless you pass --force)
* creates .sources/ and .reels/, and config.json from config.example.json (edit it!)
* --fonts  downloads the free Noto Sans fonts (SIL Open Font License) and writes .tools/local_fonts.py
* --venv   creates the uploader's isolated environment at .upload/.venv and installs requirements-upload.txt
Then run:  python3 scripts/doctor.py
"""
import os, shutil, subprocess, sys, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
force = "--force" in sys.argv
MAP = {"tools": ".tools", "upload": ".upload", "assets": ".assets", "work": ".work"}
FONTS = {
    "NotoSans-Variable.ttf": "https://github.com/google/fonts/raw/main/ofl/notosans/NotoSans%5Bwdth%2Cwght%5D.ttf",
    "NotoSansKannada-Variable.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanskannada/NotoSansKannada%5Bwdth%2Cwght%5D.ttf",
    "OFL.txt": "https://github.com/google/fonts/raw/main/ofl/notosans/OFL.txt",
}

copied = kept = 0
for src, dst in MAP.items():
    s, d = os.path.join(ROOT, "toolkit", src), os.path.join(ROOT, dst)
    if not os.path.isdir(s):
        sys.exit(f"toolkit/{src} not found. Run this from a full clone of the repository.")
    for r, _, fs in os.walk(s):
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), s)
            t = os.path.join(d, rel)
            if f == "local_fonts.example.py":
                continue
            if os.path.exists(t) and not force:
                kept += 1
                continue
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copyfile(os.path.join(r, f), t)
            copied += 1
for d in (".sources", ".reels", ".work", ".assets/fonts"):
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)
cfg = os.path.join(ROOT, "config.json")
if not os.path.exists(cfg):
    shutil.copyfile(os.path.join(ROOT, "config.example.json"), cfg)
    print("created config.json from config.example.json: EDIT IT (channel name, URL, slots, speech recogniser)")
lf = os.path.join(ROOT, ".tools", "local_fonts.py")
if not os.path.exists(lf):
    shutil.copyfile(os.path.join(ROOT, "toolkit", "tools", "local_fonts.example.py"), lf)
print(f"copied {copied} files, kept {kept} existing")

if "--fonts" in sys.argv:
    for name, url in FONTS.items():
        t = os.path.join(ROOT, ".assets", "fonts", name)
        if os.path.exists(t) and not force:
            continue
        print("downloading", name)
        req = urllib.request.Request(url, headers={"User-Agent": "reels-installer"})
        with urllib.request.urlopen(req, timeout=60) as r, open(t, "wb") as f:
            shutil.copyfileobj(r, f)
if "--venv" in sys.argv:
    v = os.path.join(ROOT, ".upload", ".venv")
    if not os.path.exists(v):
        subprocess.run([sys.executable, "-m", "venv", v], check=True)
    subprocess.run([os.path.join(v, "bin", "python"), "-m", "pip", "install", "-q", "-r",
                    os.path.join(ROOT, "requirements-upload.txt")], check=True)
    print("uploader environment ready at .upload/.venv")
print("\nnext: pip install -r requirements.txt   (if you have not)\n      python3 scripts/doctor.py")
