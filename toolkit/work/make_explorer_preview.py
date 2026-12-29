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
shots = [("explorer-tree.png", "v=tree&sel=talk:sundarakanda-day04"), ("explorer-timeline.png", "v=scatter")]
for name, frag in shots:
    dst = os.path.join(OUT, name)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--window-size=1500,900", "--virtual-time-budget=6000", f"--screenshot={dst}",
                    f"file://{INDEX}#{frag}"], capture_output=True, timeout=120)
    print("wrote", os.path.relpath(dst, ROOT), os.path.getsize(dst) // 1024, "KB")
