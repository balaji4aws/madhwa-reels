#!/usr/bin/env python3
"""Median views per title pattern across our own public reels (from channel_stats.txt)."""
import re, os, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for line in open(os.path.join(HERE, "channel_stats.txt"), encoding="utf-8"):
    m = re.match(r"(\d{4}-\d\d-\d\d) (\S{11}) +(\d+) +\d+s +\d+% +\d+ +\d+ +\d+ +\d+ +(.*)", line)
    if m:
        t = m[4].split(" \U0001F64F")[0].strip()
        rows.append((m[1], int(m[3]), t))
pats = {
    "quote (starts or contains curly quote)": lambda t: "\u201c" in t or '"' in t or "'" in t.split()[0][:1],
    "question mark": lambda t: "?" in t,
    "starts Don't / Do not": lambda t: t.lower().startswith(("don't", "do not")),
    "starts Why": lambda t: t.lower().startswith("why"),
    "starts The Day / The ...": lambda t: t.lower().startswith("the day"),
    "has a number/digit": lambda t: bool(re.search(r"\d", t)),
    "names a figure (Hanuman/Rama/Sita/Ravana/Krishna/Madhva/Vayu)": lambda t: bool(re.search(r"Hanuman|Rama|Sita|Ravana|Krishna|Madhva|Vayu|Lakshmana", t)),
    "all reels": lambda t: True,
}
print(f"{'pattern':62} n  median  mean  >=10k  >=1k")
for name, f in pats.items():
    v = [r[1] for r in rows if f(r[2])]
    if v:
        print(f"{name:62} {len(v):>2} {round(statistics.median(v)):>6} {round(sum(v) / len(v)):>6} {sum(x >= 10000 for x in v):>5} {sum(x >= 1000 for x in v):>5}")
print("\nDon't-titles:", [(r[1], r[2][:40]) for r in rows if r[2].lower().startswith(("don't", "do not"))])
