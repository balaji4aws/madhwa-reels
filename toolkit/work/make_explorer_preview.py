#!/usr/bin/env python3
"""Take screenshots of the explorer (docs/index.html) for the README front page.

Writes docs/img/explorer-tree.png and docs/img/explorer-timeline.png using headless Chrome/Chromium.
Run after build_sources_graph.py:  python3 .work/make_explorer_preview.py
(Skips quietly if no Chrome/Chromium is installed; the README then keeps the last images.)
"""
import os, shutil, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INDEX = os.path.join(ROOT, "docs", "index.html")
OUT = os.path.join(ROOT, "docs", "img")
CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
]
chrome = next((c for c in CANDIDATES if (os.path.exists(c) or shutil.which(c))), None)
if not chrome:
    print("no Chrome/Chromium found; previews not refreshed")
    sys.exit(0)
os.makedirs(OUT, exist_ok=True)
shots = [("explorer-tree.png", "index.html", "v=tree&sel=talk:sundarakanda-day04", 900), ("explorer-timeline.png", "index.html", "v=scatter", 900),
         ("library.png", "library.html", "sort=views", 1000)]
for name, page, frag, height in shots:
    dst = os.path.join(OUT, name)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    f"--window-size=1500,{height}", "--virtual-time-budget=12000", f"--screenshot={dst}",
                    f"file://{os.path.join(ROOT, 'docs', page)}#{frag}"], capture_output=True, timeout=180)
    print("wrote", os.path.relpath(dst, ROOT), os.path.getsize(dst) // 1024, "KB")

# convert to jpeg: the library picture is big, so keep it small for the README (ffmpeg is already a requirement)
big = os.path.join(OUT, "library.png")
small = os.path.join(OUT, "library.jpg")
if os.path.exists(big):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", big, "-q:v", "4", small], capture_output=True)
    if r.returncode == 0 and os.path.exists(small):
        os.remove(big)
        print("wrote docs/img/library.jpg", os.path.getsize(small) // 1024, "KB")
    else:
        print("could not convert the library picture:", r.stderr.decode()[:200])
