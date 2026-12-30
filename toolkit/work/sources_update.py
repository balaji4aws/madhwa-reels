#!/usr/bin/env python3
"""One-off: add Sundarakanda Day 3-5 rows to docs/records/SOURCES.md from the upload
log, mark the now-public Day 1-2 rows with plain dates, refresh the header."""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(ROOT, "docs", "records", "SOURCES.md")
URLS = {"sundarakanda-day03": "https://www.youtube.com/watch?v=qEA-jca7WWs",
        "sundarakanda-day04": "https://www.youtube.com/watch?v=K7dPi1BV4S0",
        "sundarakanda-day05": "https://www.youtube.com/watch?v=DfAjVEO81XI"}

text = open(DOC, encoding="utf-8").read()

# Day 1-2 rows are public now: "goes live 2026-12-03, 6 AM IST" -> "2026-12-03"
def pub(m):
    return m.group(1) + m.group(2) + " |"
text = re.sub(r"(\| \[sundarakanda-day0[12]\]\([^)]*\) \| [^|]+\| )goes live (\d{4}-\d\d-\d\d), \d+ [AP]M IST \|", pub, text)

log = [l.split("\t") for l in open(os.path.join(ROOT, ".upload", "upload_log.tsv"), encoding="utf-8").read().splitlines() if l.strip()]
rows = []
for slug in URLS:
    spec = json.load(open(os.path.join(ROOT, ".work", slug, "reels.json"), encoding="utf-8"))
    titles = {r["num"]: f'{r["title_lead"]} {r["title_main"]}'.replace("\u201c", '"').replace("\u201d", '"') for r in spec["reels"]}
    for s, n, vid, when in [l for l in log if l[0] == slug]:
        d, hm = when.split()
        h = int(hm[:2])
        ampm = f"{h if h <= 12 else h - 12} {'AM' if h < 12 else 'PM'} IST"
        rows.append(f"| [{slug}]({URLS[slug]}) | {n} · {titles[int(n)]} | goes live {d}, {ampm} | [youtu.be/{vid}](https://youtu.be/{vid}) |")

anchor = "| [sundarakanda-day02](https://www.youtube.com/watch?v=Jz6sg4h9T8k) | 07 · A Thousand Arms, No Traffic Jams | 2026-12-03 | [youtu.be/KzCRRfcWvj0](https://youtu.be/KzCRRfcWvj0) |"
assert anchor in text, "anchor row not found"
text = text.replace(anchor, anchor + "\n" + "\n".join(rows))
text = re.sub(r"Last published: \*\*[^*]+\*\*\. Scheduled through \*\*[^*]+\*\*\. Next free slot: [^\n]+",
              "Last published: **2026-12-03, 6 AM IST**. Scheduled through **2026-12-19, 6 PM IST**. Next free slot: 2026-12-20, 6 AM IST.", text)
open(DOC, "w", encoding="utf-8").write(text)
print(f"added {len(rows)} rows")
