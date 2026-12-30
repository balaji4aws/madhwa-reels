#!/usr/bin/env python3
"""Build docs/index.html (the GitHub Pages home page): an interactive explorer of every source talk and the reels cut from it
(Tree, Timeline and Table views, filters, search, detail panel). docs/sources_graph.html is kept as a redirect to it.

Reads docs/records/SOURCES.md (the table) and, if present, .work/channel_stats_all.txt (analytics per video id, from
`channel_stats.py 2026-10-01 > .work/channel_stats_all.txt`). Writes one self-contained HTML file (no external scripts), and refreshes the Mermaid overview block inside
docs/records/SOURCES.md between the markers <!-- graph:start --> and <!-- graph:end -->.
Run:  python3 .work/build_sources_graph.py
"""
import json, os, re, html, datetime, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOC = os.path.join(ROOT, "docs", "records", "SOURCES.md")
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

# ---- search-engine visibility: plain HTML list + VideoObject markup + social tags + optional canonical/sitemap -----
import html as _h
_site = cfg.get("site", {}) or {}
_live = [r for r in reels if r["live"]]
_tname = {t["slug"]: t["name"] for t in talks}
_top = sorted([r for r in _live if r["views"]], key=lambda r: -r["views"])
_img = f"https://i.ytimg.com/vi/{_top[0]['id']}/maxresdefault.jpg" if _top else ""


def _desc(r):
    return f"{r['title']}. A short reel from the talk {_tname[r['slug']]} ({r['series']}), shared with credit on the {CHANNEL} YouTube channel."


def _ld(r):
    return {"@type": "VideoObject", "name": r["title"], "description": _desc(r), "thumbnailUrl": [f"https://i.ytimg.com/vi/{r['id']}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg"],
            "uploadDate": r["date"], "embedUrl": f"https://www.youtube.com/embed/{r['id']}", "url": f"https://www.youtube.com/watch?v={r['id']}",
            "inLanguage": "en", "isFamilyFriendly": True}


def _jsonld(items):
    j = json.dumps({"@context": "https://schema.org", "@graph": [{"@type": "ItemList", "name": f"{CHANNEL} reels", "numberOfItems": len(items),
                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": _ld(r)} for i, r in enumerate(items)]}]}, ensure_ascii=False)
    return '<script type="application/ld+json">' + j.replace("</", "<\\/") + "</script>"


def _seo_list(kind):
    out = ['<div id="seo"><h1>%s reels</h1><p>Short vertical videos cut from Kannada devotional talks of the Madhwa tradition, shared with the speaker credited and a link to the full talk. %d reels from %d talks.</p>' % (_h.escape(CHANNEL), len(_live), n_src)]
    for s in ser_order:
        ts = [t for t in talks if t["series"] == s and any(r["live"] and r["slug"] == t["slug"] for r in reels)]
        if not ts:
            continue
        out.append("<h2>%s</h2>" % _h.escape(s))
        for t in ts:
            out.append('<h3><a href="%s">%s</a></h3><ul>' % (_h.escape(t["url"]), _h.escape(t["name"])))
            for r in _live:
                if r["slug"] == t["slug"]:
                    out.append('<li><a href="%s">%s</a> (%s)</li>' % (_h.escape(r["link"]), _h.escape(r["title"]), r["date"]))
            out.append("</ul>")
    out.append("</div>")
    return "".join(out)


def _head(kind, title, desc):
    url = (_site.get("library_url") if kind == "library" else _site.get("explorer_url")) or ""
    h = [f'<meta property="og:type" content="website"><meta property="og:site_name" content="{_h.escape(CHANNEL)}">',
         f'<meta property="og:title" content="{_h.escape(title)}"><meta property="og:description" content="{_h.escape(desc)}">',
         '<meta name="twitter:card" content="summary_large_image">']
    if _img:
        h.append(f'<meta property="og:image" content="{_img}">')
    if url:
        h.append(f'<link rel="canonical" href="{_h.escape(url)}"><meta property="og:url" content="{_h.escape(url)}">')
    if kind == "library":
        h.append(_jsonld(_live))
    return "\n".join(h)


def _fill(tpl, kind, title, desc):
    return (tpl.replace("__SEO_HEAD__", _head(kind, title, desc)).replace("__SEO_BODY__", _seo_list(kind)))


_LT = "Madhwa16 reel library: Kannada devotional teachings in short videos"
_LD = f"Watch {len(_live)} short reels from Kannada devotional talks of the Madhwa tradition. Hover a reel to play it; each links to the full talk."
_ET = "Madhwa16 reel explorer: every talk and the reels cut from it"
_ED = "A map of every source talk and the reels cut from it, with views and shares, as a tree, a timeline or a table."

page = _fill(open(TEMPLATE, encoding="utf-8").read(), "explorer", _ET, _ED).replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL)
open(OUT, "w", encoding="utf-8").write(page)
_lib = open(os.path.join(ROOT, ".work", "library_template.html"), encoding="utf-8").read()
open(os.path.join(ROOT, "docs", "library.html"), "w", encoding="utf-8").write(
    _fill(_lib, "library", _LT, _LD).replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL))
# installable-app files for the standalone pages
open(os.path.join(ROOT, "docs", "sw.js"), "w", encoding="utf-8").write(open(os.path.join(ROOT, ".work", "sw_template.js"), encoding="utf-8").read().replace("__STAMP__", stamp))
open(os.path.join(ROOT, "docs", "manifest.webmanifest"), "w", encoding="utf-8").write(open(os.path.join(ROOT, ".work", "manifest_template.json"), encoding="utf-8").read().replace("__CHANNEL__", CHANNEL))
# ready-to-copy files for your own website (same pages, the explorer renamed explorer.html, plus a sitemap if the addresses are set)
_exp = os.path.join(ROOT, ".work", "site_export")
os.makedirs(_exp, exist_ok=True)
_lp = open(os.path.join(ROOT, "docs", "library.html"), encoding="utf-8").read().replace('href="index.html"', 'href="explorer.html"')
_strip = lambda x: re.sub(r'<link rel="(manifest|apple-touch-icon)"[^>]*>', "", x)
_lp = _strip(_lp)
open(os.path.join(_exp, "library.html"), "w", encoding="utf-8").write(_lp)
open(os.path.join(_exp, "explorer.html"), "w", encoding="utf-8").write(_strip(open(OUT, encoding="utf-8").read().replace('href="index.html"', 'href="explorer.html"')))
_urls = [u for u in (_site.get("library_url"), _site.get("explorer_url")) if u]
if _urls:
    open(os.path.join(_exp, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{_h.escape(u)}</loc><lastmod>{stamp}</lastmod></url>\n" for u in _urls) + "</urlset>\n")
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
for _path in (DOC,):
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
