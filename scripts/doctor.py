#!/usr/bin/env python3
"""Check this computer and the project folder, and say exactly what is missing. Exit code 1 if anything FAILS.
Usage: python3 scripts/doctor.py"""
import importlib.util, json, os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
res = []
def add(level, what, fix=""):
    res.append((level, what, fix))
def run(*a):
    try:
        return subprocess.run(a, capture_output=True, text=True, timeout=30).stdout + ""
    except Exception:
        return ""

add("PASS" if sys.version_info >= (3, 10) else "FAIL", f"Python {sys.version.split()[0]} at {sys.executable}", "Use Python 3.10 or newer. Run EVERY later command with this same interpreter (best: a virtual environment, see the README).")
for t in ("ffmpeg", "ffprobe"):
    add("PASS" if shutil.which(t) else "FAIL", f"{t} on PATH", "Install ffmpeg (macOS: brew install ffmpeg; Ubuntu: sudo apt install ffmpeg).")
if shutil.which("ffmpeg"):
    enc = run("ffmpeg", "-hide_banner", "-encoders")
    flt = run("ffmpeg", "-hide_banner", "-filters")
    for name, hay in (("libx264", enc), ("aac", enc), ("overlay", flt), ("silencedetect", flt), ("signalstats", flt)):
        add("PASS" if name in hay else "FAIL", f"ffmpeg has {name}", "Use a full ffmpeg build (libx264 and the standard filters).")
try:
    from PIL import Image, features
    add("PASS", f"Pillow {Image.__version__ if hasattr(Image, '__version__') else ''}".strip())
    add("PASS" if features.check("raqm") else "WARN", "Pillow has libraqm (correct Kannada shaping)",
        "Only needed if Kannada text is drawn on screen; install libraqm and reinstall Pillow (pip install --force-reinstall Pillow).")
except ImportError:
    add("FAIL", "Pillow installed", "pip install -r requirements/core.txt")
add("PASS" if importlib.util.find_spec("numpy") else "FAIL", "numpy installed", "pip install -r requirements/core.txt")
add("PASS" if shutil.which("yt-dlp") or importlib.util.find_spec("yt_dlp") else "WARN", "yt-dlp installed (downloads talks)", "pip install yt-dlp")
add("PASS" if os.path.exists("/usr/share/dict/words") else "WARN", "English word list for the spelling check (/usr/share/dict/words)",
    "Ubuntu: sudo apt install wamerican. Without it the spelling check only knows the name list.")
for rel, fix in ((".tools/reel_builder.py", "python3 scripts/install.py"), (".upload/youtube_upload.py", "python3 scripts/install.py"),
                 (".tools/local_fonts.py", "python3 scripts/install.py --fonts"), ("config.json", "python3 scripts/install.py")):
    add("PASS" if os.path.exists(os.path.join(ROOT, rel)) else "FAIL", f"{rel} present", fix)
fnt = os.path.join(ROOT, ".assets", "fonts", "NotoSans-Variable.ttf")
add("PASS" if os.path.exists(fnt) else "FAIL", "Noto Sans font (.assets/fonts/NotoSans-Variable.ttf)", "python3 scripts/install.py --fonts")
add("PASS" if os.path.exists(os.path.join(ROOT, ".assets", "watermark.png")) else "WARN", "watermark.png made",
    "python3 .assets/make_watermark.py   (after editing config.json: channel url and icon)")
try:
    c = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    add("PASS" if c["channel"]["name"] != "Your Channel" else "WARN", f"config.json channel = {c['channel']['name']}", "Edit config.json with your channel's name, URL and icon.")
    icon = os.path.join(ROOT, c["channel"]["icon"]) if not os.path.isabs(c["channel"]["icon"]) else c["channel"]["icon"]
    add("PASS" if os.path.exists(icon) else "WARN", "channel icon file exists", f"Put a square channel icon at {c['channel']['icon']} (the watermark skips it if missing).")
    add("PASS", f"speech recogniser backend = {c['asr']['backend']}", "")
except Exception as e:
    add("WARN", "config.json readable", str(e))
vp = os.path.join(ROOT, ".upload", ".venv", "bin", "python")
if os.path.exists(vp):
    ok = subprocess.run([vp, "-c", "import googleapiclient, google_auth_oauthlib"], capture_output=True).returncode == 0
    add("PASS" if ok else "FAIL", "uploader environment has the Google libraries", "python3 scripts/install.py --venv")
else:
    add("WARN", "uploader environment (.upload/.venv)", "python3 scripts/install.py --venv   (only needed to upload)")
add("PASS" if os.path.exists(os.path.join(ROOT, ".upload", "client_secret.json")) else "WARN", "YouTube client_secret.json in .upload/",
    "Follow .upload/SETUP.md (only needed to upload).")
mark = {"PASS": "  ok  ", "WARN": " WARN ", "FAIL": " FAIL "}
for lvl, what, fix in res:
    print(f"[{mark[lvl]}] {what}" + (f"\n         -> {fix}" if lvl != "PASS" and fix else ""))
n = {k: sum(1 for r in res if r[0] == k) for k in mark}
print(f"\n{n['PASS']} ok, {n['WARN']} warnings, {n['FAIL']} failures")
sys.exit(1 if n["FAIL"] else 0)
