#!/usr/bin/env python3
"""Build docs/index.html (the GitHub Pages home page): an interactive explorer of every source talk and the reels cut from it
(Tree, Timeline and Table views, filters, search, detail panel). docs/sources_graph.html is kept as a redirect to it.

Reads docs/SOURCES.md (the table) and, if present, .work/channel_stats_all.txt (analytics per video id, from
`channel_stats.py 2026-10-01 > .work/channel_stats_all.txt`). Writes one self-contained HTML file (no external scripts), and refreshes the Mermaid overview block inside
docs/SOURCES.md between the markers <!-- graph:start --> and <!-- graph:end -->.
Run:  python3 .work/build_sources_graph.py
"""
import json, os, re, html, datetime, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(ROOT, "docs", "SOURCES.md")
OUT = os.path.join(ROOT, "docs", "index.html")
OLD = os.path.join(ROOT, "docs", "sources_graph.html")
TEMPLATE = os.path.join(ROOT, ".work", "graph_template.html")
STATS = os.path.join(ROOT, ".work", "channel_stats_all.txt")
if not os.path.exists(STATS):
    STATS = os.path.join(ROOT, ".work", "channel_stats.txt")

sys.path.insert(0, os.path.join(ROOT, ".tools"))
from project_config import cfg  # noqa: E402
CHANNEL = cfg["channel"]["name"]
text = open(DOC, encoding="utf-8").read()
views = {}
if os.path.exists(STATS):
    for line in open(STATS, encoding="utf-8"):
        m = re.match(r"(\d{4}-\d\d-\d\d) (\S{11}) +(\d+) +(\d+)s +(\d+)% +(\d+) +(\d+) +(\d+) +(\d+)", line)
        if m:
            views[m[2]] = dict(views=int(m[3]), dur=int(m[4]), pct=int(m[5]), likes=int(m[6]), cmt=int(m[7]), shr=int(m[8]), subs=int(m[9]))

row = re.compile(r"^\| \[([^\]]+)\]\((https?://[^)]+)\) \| (\d+) · (.+?) \| (.+?) \| \[youtu\.be/([^\]]+)\]\(([^)]+)\) \|\s*$")
sources = {}
order = []
for line in text.splitlines():
    m = row.match(line)
    if not m:
        continue
    slug, url, num, title, when, vid, link = m.groups()
    if slug not in sources:
        sources[slug] = {"slug": slug, "url": url, "reels": []}
        order.append(slug)
    live = when.lower().startswith("goes live")
    sources[slug]["reels"].append({
        "num": int(num), "title": title.strip(), "when": when.replace("goes live", "goes live").strip(),
        "live": not live, "id": vid, "link": link, "stats": views.get(vid)})


TALK_NAMES = {
    "madhwacharya-avatara": "Madhwacharya Avatara",
    "satyaparayana-mahime": "Satyaparayana Mahime",
    "madhwa-mata-prabhanjanacharya": "Madhwa Mata \u00b7 Prabhanjanacharya",
    "sandhyavandane-tulasi-prabhanjanacharya": "Sandhyavandane & Tulasi \u00b7 Prabhanjanacharya",
    "madhwajayanti-sarkara": "Madhwajayanti \u00b7 Sarkara",
    "karthika-snana-arghya": "Karthika Snana & Arghya",
    "divine-effects-daily-rituals": "Divine Effects of Daily Rituals",
}


def series_of(slug):
    if slug.startswith("kallapura-sundarakanda"):
        return "Sundarakanda 2016 · Vid. Kallapura Pavamanachar"
    if slug.startswith("sundarakanda"):
        return "Sundarakanda · Vid. Sathyamurthy Achar"
    if slug.startswith("venkatachala"):
        return "Venkatachala series"
    return TALK_NAMES.get(slug, slug.replace("-", " ").capitalize())


def nice(slug):
    m = re.search(r"(?:day|ep)(\d+)$", slug)
    if slug.startswith("kallapura-sundarakanda") and m:
        return f"Kallapura \u00b7 Day {int(m[1])}"
    if slug.startswith("sundarakanda") and m:
        return f"Sathyamurthy \u00b7 Day {int(m[1])}"
    if slug.startswith("venkatachala") and m:
        return f"Venkatachala \u00b7 Episode {int(m[1])}"
    return TALK_NAMES.get(slug, slug.replace("-", " ").capitalize())


series = {}
for slug in order:
    series.setdefault(series_of(slug), []).append(slug)
rank = ["Venkatachala series"] + list(TALK_NAMES.values()) + ["Sundarakanda · Vid. Sathyamurthy Achar", "Sundarakanda 2016 · Vid. Kallapura Pavamanachar"]
n_src = len(order)
n_reels = sum(len(sources[x]["reels"]) for x in order)
stamp = datetime.date.today().isoformat()
ser_order = sorted(series, key=lambda x: rank.index(x) if x in rank else 99)


def _k(x):
    m = re.search(r"(\d+)$", x)
    return (int(m[1]) if m else 0, order.index(x))


talks, reels = [], []
for sname in ser_order:
    for slug in sorted(series[sname], key=_k):
        src = sources[slug]
        talks.append({"slug": slug, "name": nice(slug), "series": sname, "url": src["url"], "n": len(src["reels"])})
        for r in sorted(src["reels"], key=lambda r: r["num"]):
            st = r["stats"] or {}
            dm = re.search(r"\d{4}-\d\d-\d\d", r["when"])
            reels.append({"id": r["id"], "slug": slug, "series": sname, "num": r["num"], "title": r["title"], "when": r["when"],
                          "date": dm[0] if dm else stamp, "live": r["live"], "link": r["link"],
                          "views": st.get("views"), "dur": st.get("dur"), "pct": st.get("pct"), "likes": st.get("likes"),
                          "cmt": st.get("cmt"), "shr": st.get("shr"), "subs": st.get("subs")})
payload = {"series": ser_order, "talks": talks, "reels": reels, "totals": {"talks": n_src, "reels": n_reels}}
page = open(TEMPLATE, encoding="utf-8").read().replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL)
open(OUT, "w", encoding="utf-8").write(page)
_lib = open(os.path.join(ROOT, ".work", "library_template.html"), encoding="utf-8").read()
open(os.path.join(ROOT, "docs", "library.html"), "w", encoding="utf-8").write(
    _lib.replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL))
open(OLD, "w", encoding="utf-8").write('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=index.html"><title>Moved</title><a href="index.html">Open the reels explorer</a>\n')

# Mermaid overview (renders natively on GitHub): series -> talks, with reel counts
mm = ["```mermaid", "flowchart LR", '  CH(["%s: %d reels from %d talks"])' % (CHANNEL, n_reels, n_src)]
for i, (s, slugs) in enumerate(sorted(series.items(), key=lambda kv: rank.index(kv[0]) if kv[0] in rank else 99)):
    tot = sum(len(sources[x]["reels"]) for x in slugs)
    mm.append('  CH --> S%d["%s<br/>%d talks, %d reels"]' % (i, html.escape(s, quote=False), len(slugs), tot))
    for j, slug in enumerate(sorted(slugs, key=lambda x: (int((re.search(r'(\d+)$', x) or [0, 0])[1]), order.index(x)))):
        mm.append('  S%d --> T%d_%d["%s<br/>%d reels"]' % (i, i, j, html.escape(nice(slug) if series_of(slug) != "Other talks" else nice(slug), quote=False), len(sources[slug]["reels"])))
mm.append("```")
block = "<!-- graph:start -->\n" + "\n".join(mm) + "\n<!-- graph:end -->"
for _path in (DOC, os.path.join(ROOT, "README.md")):
    if not os.path.exists(_path):
        continue
    _t = open(_path, encoding="utf-8").read()
    if "<!-- graph:start -->" in _t:
        _t = re.sub(r"<!-- graph:start -->.*?<!-- graph:end -->", lambda m: block, _t, flags=re.S)
        open(_path, "w", encoding="utf-8").write(_t)
_prev = os.path.join(ROOT, ".work", "make_explorer_preview.py")
if os.path.exists(_prev):
    import subprocess
    subprocess.run([sys.executable, _prev], check=False)
print("wrote", OUT, f"({n_src} talks, {n_reels} reels, {len(views)} with analytics)")
