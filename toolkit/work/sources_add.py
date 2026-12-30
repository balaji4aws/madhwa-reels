#!/usr/bin/env python3
"""Append scheduled rows for one or more slugs to docs/records/SOURCES.md, right
after the last existing table row, from .upload/upload_log.tsv and each
slug's reels.json. Then refresh 'Scheduled through' / 'Next free slot'
from the latest row added. Skips a slug that already has rows.
Usage: sources_add.py <slug> [slug ...]"""
import json, os, re, sys
from datetime import datetime, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(ROOT, "docs", "records", "SOURCES.md")
text = open(DOC, encoding="utf-8").read()
log = [l.split("\t") for l in open(os.path.join(ROOT, ".upload", "upload_log.tsv"), encoding="utf-8").read().splitlines() if l.strip()]


def ampm(h):
    return f"{h if 0 < h <= 12 else (12 if h == 0 else h - 12)} {'AM' if h < 12 else 'PM'} IST"


rows, last = [], None
for slug in sys.argv[1:]:
    if f"| [{slug}](" in text:
        print("skip (already present):", slug)
        continue
    spec = json.load(open(os.path.join(ROOT, ".work", slug, "reels.json"), encoding="utf-8"))
    url = spec["source_url"]
    titles = {r["num"]: f'{r["title_lead"]} {r["title_main"]}'.replace("\u201c", '"').replace("\u201d", '"') for r in spec["reels"]}
    for s, n, vid, when in [l for l in log if l[0] == slug]:
        d, hm = when.split()
        rows.append(f"| [{slug}]({url}) | {n} · {titles[int(n)]} | goes live {d}, {ampm(int(hm[:2]))} | [youtu.be/{vid}](https://youtu.be/{vid}) |")
        last = datetime.strptime(when, "%Y-%m-%d %H:%M")
        # the reel's type (Lesson, Story, Analogy, Humour or Glory) from the spec, for the library's type filter
        _ty = next((r.get("type") for r in spec["reels"] if int(r["num"]) == int(n)), None)
        if _ty in ("Lesson", "Story", "Analogy", "Humour", "Glory"):
            _tp = os.path.join(ROOT, "docs", "records", "reel_tags.tsv")
            _have = open(_tp, encoding="utf-8").read() if os.path.exists(_tp) else ""
            if vid not in _have:
                open(_tp, "a", encoding="utf-8").write(f"{vid}\t{_ty}\n")

if not rows:
    sys.exit("nothing to add")
lines = text.split("\n")
idx = max(i for i, l in enumerate(lines) if l.startswith("| [") and "youtu.be/" in l)
lines[idx + 1:idx + 1] = rows
text = "\n".join(lines)
sys.path.insert(0, os.path.join(ROOT, ".tools"))
try:
    from project_config import slots as _slots
    _s = sorted(_slots())
except Exception:
    _s = [(6, 0), (18, 0)]
nxt = None
for _d in (0, 1):
    for _h, _m in _s:
        _c = (last + timedelta(days=_d)).replace(hour=_h, minute=_m)
        if _c > last and nxt is None:
            nxt = _c
text = re.sub(r"Scheduled through \*\*[^*]+\*\*\. Next free slot: [^\n]+",
              f"Scheduled through **{last:%Y-%m-%d}, {ampm(last.hour)}**. Next free slot: {nxt:%Y-%m-%d}, {ampm(nxt.hour)}.", text)
open(DOC, "w", encoding="utf-8").write(text)
print(f"added {len(rows)} rows; scheduled through {last:%Y-%m-%d %H:%M}")

# refresh the interactive graph and the overview block in SOURCES.md
import subprocess
subprocess.run([sys.executable, os.path.join(ROOT, ".work", "build_sources_graph.py")], check=False)

# keep the local records safe: best-effort backup (scripts/backup.py skips it when nothing changed)
_bk = os.path.join(ROOT, "scripts", "backup.py")
if os.path.exists(_bk):
    subprocess.run([sys.executable, _bk, "--quiet"], check=False)
