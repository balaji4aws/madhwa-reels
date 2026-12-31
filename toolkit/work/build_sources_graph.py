#!/usr/bin/env python3
"""Build docs/index.html (the GitHub Pages home page): an interactive explorer of every source talk and the reels cut from it
(Tree, Timeline and Table views, filters, search, detail panel). docs/sources_graph.html is kept as a redirect to it.

Reads docs/records/SOURCES.md (the table) and, if present, .work/channel_stats_all.txt (analytics per video id, from
`channel_stats.py 2026-10-01 > .work/channel_stats_all.txt`). Writes one self-contained HTML file (no external scripts), and refreshes the Mermaid overview block inside
docs/records/SOURCES.md between the markers <!-- graph:start --> and <!-- graph:end -->.
Run:  python3 .work/build_sources_graph.py
"""
import glob, shutil, json, os, re, html, datetime, sys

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
_health = {}
_hp = os.path.join(ROOT, ".work", "reel_health.json")
if os.path.exists(_hp):
    try:
        _health = json.load(open(_hp, encoding="utf-8"))
    except Exception:
        _health = {}
_dropped = set(_health.get("gone", [])) | set(_health.get("private", [])) | set(_health.get("stuck", []))
_noembed = set(_health.get("noembed", []))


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
    if vid in _dropped and not live:
        continue                      # deleted, private or stuck on YouTube: left out of the pages (see .work/reel_health.py)
    sources[slug]["reels"].append({
        "num": int(num), "title": title.strip(), "when": when.replace("goes live", "goes live").strip(),
        "live": not live, "id": vid, "link": link, "stats": views.get(vid), "noembed": vid in _noembed})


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



def _trim(text, n):
    """Cut at the end of a sentence that fits in n characters, else at a word, with an ellipsis."""
    text = text.strip()
    if len(text) <= n:
        return text
    cut = [m.end() for m in re.finditer(r"[.?!।]\s", text[:n + 1])]
    if cut and cut[-1] > n * 0.5:
        return text[:cut[-1]].strip()
    return text[:n].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def _caption(slug, num):
    """Read the reel's local caption file (if you have it): Kannada summary, English summary, credit line."""
    fs = glob.glob(os.path.join(ROOT, ".reels", slug, f"{slug}_{int(num):02d}_*.caption.txt"))
    if not fs:
        return {}
    t = open(fs[0], encoding="utf-8").read()
    m = re.search(r"DESCRIPTION\n(.*?)\n\nHASHTAGS", t, re.S)
    if not m:
        return {}
    parts = [" ".join(p.split()) for p in m.group(1).split("\n\n") if p.strip()]
    en = parts[0] if parts else ""
    kn = next((p for p in parts[1:] if re.search(r"[\u0C80-\u0CFF]", p)), "")
    # drop the speaker credit that ends the Kannada paragraph (it is shown separately)
    _cut = [m.start() for m in re.finditer(r"(?:(?<=\s)|^)(?:ವಿದ್ವಾನ್|ಡಾ\.|ಶ್ರೀ|ಪೂಜ್ಯ)", kn) if len(kn) - m.start() < 170 and re.search(r"ಪ್ರವಚನ|ಅಧ್ಯಾತ್ಮ|ಮಠ", kn[m.start():])]
    if _cut:
        kn = kn[:_cut[0]].strip()
    k = max(en.rfind("From the "), en.rfind('From "'))
    credit = re.sub(r"\s*Full talk:?.*$", "", en[k:]).strip() if k >= 0 else ""
    credit = re.sub(r"https?://\S+", "", credit).strip()
    body = (en[:k] if k >= 0 else en).replace("🙏", "").strip()
    return {"en": _trim(body, 260), "kn": _trim(kn, 240), "credit": credit}


_tags = {}
_tp = os.path.join(ROOT, "docs", "records", "reel_tags.tsv")
if os.path.exists(_tp):
    for _l in open(_tp, encoding="utf-8"):
        _p = _l.rstrip("\n").split("\t")
        if len(_p) >= 2 and _p[0]:
            _tags[_p[0]] = _p[1]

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
                          "views": st.get("views"), "noembed": bool(r.get("noembed")), "dur": st.get("dur"), "pct": st.get("pct"), "likes": st.get("likes"),
                          "cmt": st.get("cmt"), "shr": st.get("shr"), "subs": st.get("subs"), "type": _tags.get(r["id"], ""), **_caption(slug, r["num"])})
# where in the full talk each reel was cut (seconds), from the reel specs: the "continue the full talk" button starts there
for _r in reels:
    _sp = os.path.join(ROOT, ".work", _r["slug"], "reels.json")
    if os.path.exists(_sp):
        try:
            _items = json.load(open(_sp, encoding="utf-8")).get("reels") or []
            _m = next((x for x in _items if int(x.get("num", -1)) == int(_r["num"])), None)
            if _m and _m.get("start") is not None:
                _r["st"] = int(float(_m["start"]))
        except Exception:
            pass
json.dump({t["slug"]: {"name": t["name"], "series": t["series"], "url": t["url"]} for t in talks}, open(os.path.join(ROOT, ".work", "talk_names.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
payload = {"series": ser_order, "talks": talks, "reels": reels, "totals": {"talks": n_src, "reels": n_reels}}

# ---- search-engine visibility: plain HTML list + VideoObject markup + social tags + optional canonical/sitemap -----
import html as _h
_site = dict(cfg.get("site", {}) or {})
for _k in ("library_url", "explorer_url", "contact_email", "goatcounter"):
    if os.environ.get("M16_SITE_" + _k.upper()):
        _site[_k] = os.environ["M16_SITE_" + _k.upper()]
# Kannada written for reels whose description was English only (machine-translated, .work/i18n/kn.json)
_kn_extra_f = os.path.join(ROOT, ".work", "i18n", "kn.json")
if os.path.exists(_kn_extra_f):
    _kn_extra = json.load(open(_kn_extra_f, encoding="utf-8"))
    for r in reels:
        if not r.get("kn") and r["id"] in _kn_extra:
            r["kn"] = _trim(_kn_extra[r["id"]]["desc"], 240)
_live = [r for r in reels if r["live"]]
def _readme_counts():
    """Keep the README's one line of numbers current (made, live, views, best reel)."""
    p = os.path.join(ROOT, "README.md")
    if not os.path.exists(p):
        return
    t = open(p, encoding="utf-8").read()
    vs = [r["views"] for r in _live if r.get("views")]
    if not vs:
        return
    tot, best = sum(vs), max(vs)
    day = datetime.date.today()
    line = (f"As of {day.day} {day.strftime('%b %Y')}, **{n_reels} reels** have been made from **{n_src} talks**: {len(_live)} are live\n"
            f"and the rest are scheduled. The live reels have about **{tot / 1e6:.1f} million views**; the best one has {round(best / 1000)}k. I did it with free\n"
            "tools and an AI assistant.")
    new = re.sub(r"As of [^\n]*\*\*\d+ reels\*\*.*?tools and an AI assistant\.", lambda m: line, t, count=1, flags=re.S)
    if new != t:
        open(p, "w", encoding="utf-8").write(new)
_readme_counts()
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
            out.append('<h3><a href="talks/%s.html">%s</a></h3><ul>' % (t["slug"], _h.escape(t["name"])))
            for r in _live:
                if r["slug"] == t["slug"]:
                    out.append('<li><a href="%s">%s</a> (%s)%s</li>' % (_h.escape(r["link"]), _h.escape(r["title"]), r["date"], (" " + _h.escape(r["kn"][:110])) if r.get("kn") else ""))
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
    if _site.get("goatcounter"):   # optional privacy-friendly counter (no cookies, no visitor data); see docs/guides/EMBED.md
        h.append(f'<script data-goatcounter="https://{_h.escape(_site["goatcounter"])}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>')
    return "\n".join(h)


def _fill(tpl, kind, title, desc):
    return (tpl.replace("__SEO_HEAD__", _head(kind, title, desc)).replace("__SEO_BODY__", _seo_list(kind)))


_LT = "Madhwa Reels — Quick Teachings"
_LD = f"Watch {len(_live)} short reels from Kannada devotional talks of the Madhwa tradition. Hover a reel to play it; each links to the full talk."
_ET = "Madhwa16 reel explorer: every talk and the reels cut from it"
_ED = "A map of every source talk and the reels cut from it, with views and shares, as a tree, a timeline or a table."

page = _fill(open(TEMPLATE, encoding="utf-8").read(), "explorer", _ET, _ED).replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL)
open(OUT, "w", encoding="utf-8").write(page)
_lib = open(os.path.join(ROOT, ".work", "library_template.html"), encoding="utf-8").read()
open(os.path.join(ROOT, "docs", "library.html"), "w", encoding="utf-8").write(
    _fill(_lib, "library", _LT, _LD).replace("__DATA__", json.dumps(payload, ensure_ascii=False)).replace("__STAMP__", stamp).replace("__CHANNEL__", CHANNEL))

# ---- one page per talk: its reels, the credit, and a link to the full talk (good for search and for viewers) ----
def _site_base():
    u = (_site.get("library_url") or "")
    return u.rsplit("/", 1)[0] + "/" if u else ""


def _talk_pages():
    tt = open(os.path.join(ROOT, ".work", "talk_template.html"), encoding="utf-8").read()
    outdir = os.path.join(ROOT, "docs", "talks")
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "*.html")):
        os.remove(f)
    done = []
    live_talks = [t for t in talks if any(r["live"] and r["slug"] == t["slug"] for r in reels)]
    for i, t in enumerate(live_talks):
        rs = sorted([r for r in reels if r["live"] and r["slug"] == t["slug"]], key=lambda r: r["num"])
        credits = [r.get("credit") for r in rs if r.get("credit")]
        credit = max(set(credits), key=credits.count) if credits else ""
        title = f"{t['name']}: {len(rs)} reels from this talk | {CHANNEL}"
        desc = f"{len(rs)} short reels cut from the talk {t['name']} ({t['series']}), shared with credit on the {CHANNEL} YouTube channel. " + (credit + " " if credit else "") + "Watch the reels or the full talk."
        url = (_site_base() + "talks/" + t["slug"] + ".html") if _site_base() else ""
        head = [f'<meta property="og:type" content="website"><meta property="og:title" content="{_h.escape(title)}"><meta property="og:description" content="{_h.escape(desc)}"><meta name="twitter:card" content="summary_large_image">',
                f'<meta property="og:image" content="https://i.ytimg.com/vi/{rs[0]["id"]}/maxresdefault.jpg">']
        if url:
            head.append(f'<link rel="canonical" href="{_h.escape(url)}"><meta property="og:url" content="{_h.escape(url)}">')
        head.append(_jsonld(rs))
        cards = []
        for r in rs:
            tag = (f"<p>{_h.escape(r['type'])}</p>" if r.get("type") else "")
            cards.append(f'<li class="card"><a class="th" href="../library.html#play={r["id"]}" aria-label="Play {_h.escape(r["title"])}"><img loading="lazy" width="300" height="533" src="../thumb/{r["id"]}.webp" onerror="this.onerror=null;this.src=\'https://i.ytimg.com/vi/{r["id"]}/mqdefault.jpg\'" alt="{_h.escape(r["title"])}"></a>'
                         f'<h2>{_h.escape(r["title"])}</h2>' + (f'<p class="kn" lang="kn">{_h.escape(r["kn"])}</p>' if r.get("kn") else "") + (f'<p class="en">{_h.escape(r["en"])}</p>' if r.get("en") else "") + tag +
                         f'<div class="row"><a href="../library.html#play={r["id"]}">Play here</a><a href="{_h.escape(r["link"])}" target="_blank" rel="noopener">YouTube ↗</a><span style="color:var(--mute);font-size:12px">{r["date"]}</span></div></li>')
        sib = [x for x in live_talks if x["series"] == t["series"]]
        j = sib.index(t)
        nav = ""
        if j > 0:
            nav += f'<a class="btn" href="{sib[j-1]["slug"]}.html">← {_h.escape(sib[j-1]["name"])}</a>'
        if j < len(sib) - 1:
            nav += f'<a class="btn" href="{sib[j+1]["slug"]}.html">{_h.escape(sib[j+1]["name"])} →</a>'
        body = (f'<h1>{_h.escape(t["name"])}</h1><p class="credit">{_h.escape(credit) if credit else _h.escape(t["series"])}</p>'
                + (f'<div class="talkplayer"><iframe loading="lazy" src="https://www.youtube-nocookie.com/embed/{_vid}?rel=0&playsinline=1" title="Full talk: {_h.escape(t["name"])}" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe></div>' if (_vid := (re.search(r"(?:v=|youtu\.be/|embed/)([\w-]{11})", t["url"]) or [None, None])[1]) else "") +
                f'<div class="acts"><a class="btn pri" href="{_h.escape(t["url"])}" target="_blank" rel="noopener">Watch the full talk on YouTube ↗</a><a class="btn" href="../library.html">More reels</a></div>'
                f'<ul class="grid">{"".join(cards)}</ul><div class="more">{nav}</div>')
        page = (tt.replace("__SEO_HEAD__", "\n".join(head)).replace("__TITLE__", _h.escape(title)).replace("__DESC__", _h.escape(desc, quote=True))
                  .replace("__SERIES__", _h.escape(t["series"])).replace("__BODY__", body).replace("__CHANNEL__", CHANNEL))
        open(os.path.join(outdir, t["slug"] + ".html"), "w", encoding="utf-8").write(page)
        done.append(t["slug"])
    return done


_talk_done = _talk_pages()


# ---- data feeds for your own website: reels.json and an Atom feed of the newest reels -----------------------------
import hashlib, subprocess as _sp
from xml.sax.saxutils import escape as _x


def _pages_base():
    """https://<owner>.github.io/<repo>/ from the git remote, or '' when it cannot be told."""
    try:
        u = _sp.run(["git", "remote", "get-url", "origin"], cwd=ROOT, text=True, capture_output=True).stdout.strip()
        m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?$", u)
        return f"https://{m.group(1)}.github.io/{m.group(2)}/" if m else ""
    except Exception:
        return ""


_when = {}
_lp = os.path.join(ROOT, ".upload", "upload_log.tsv")
if os.path.exists(_lp):
    for _l in open(_lp, encoding="utf-8"):
        _p = _l.rstrip("\n").split("\t")
        if len(_p) >= 4 and _p[2]:
            _when[_p[2]] = _p[3]


def _iso(r):
    w = _when.get(r["id"])
    return (w.replace(" ", "T") + ":00+05:30") if w else (r["date"] + "T12:00:00+05:30")


def _tz_today():
    try:
        from project_config import tz
        return datetime.datetime.now(tz()).date().isoformat()
    except Exception:
        return datetime.date.today().isoformat()


def _feeds(base, outdir):
    live = sorted([r for r in reels if r["live"]], key=lambda r: (_iso(r), r["id"]), reverse=True)
    today = _tz_today()
    pick = sorted(live, key=lambda r: r["id"])
    rod = pick[int(hashlib.sha256(today.encode()).hexdigest(), 16) % len(pick)] if pick else None
    tn = {t["slug"]: t for t in talks}

    def item(r):
        t = tn[r["slug"]]
        return {"id": r["id"], "title": r["title"], "kn": r.get("kn", ""), "en": r.get("en", ""), "type": r.get("type", ""), "date": r["date"], "published": _iso(r),
                "talk": t["name"], "talkSlug": r["slug"], "series": r["series"], "credit": r.get("credit", ""), "reelNumber": r["num"], "views": r.get("views"),
                "watchUrl": r["link"], "embedUrl": f"https://www.youtube-nocookie.com/embed/{r['id']}", "fullTalkUrl": t["url"],
                "talkPage": (base + "talks/" + r["slug"] + ".html") if base else "talks/" + r["slug"] + ".html",
                "libraryUrl": (base + "library.html#play=" + r["id"]) if base else "library.html#play=" + r["id"],
                "shareUrl": (base + "r/" + r["id"] + ".html") if base else "r/" + r["id"] + ".html",
                "thumbnail": {"medium": f"https://i.ytimg.com/vi/{r['id']}/mqdefault.jpg", "high": f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg", "max": f"https://i.ytimg.com/vi/{r['id']}/maxresdefault.jpg"}}

    doc = {"schema": 1, "channel": {"name": CHANNEL, "url": cfg["channel"]["url"], "subscribeUrl": cfg["channel"]["url"] + "?sub_confirmation=1"},
           "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "count": len(live),
           "reelOfTheDay": {"date": today, "id": rod["id"]} if rod else None, "series": [x for x in ser_order if any(r["series"] == x for r in live)],
           "talks": [{"slug": t["slug"], "name": t["name"], "series": t["series"], "fullTalkUrl": t["url"], "reels": sum(1 for r in live if r["slug"] == t["slug"]),
                      "page": (base + "talks/" + t["slug"] + ".html") if base else "talks/" + t["slug"] + ".html"} for t in talks if any(r["slug"] == t["slug"] for r in live)],
           "reels": [item(r) for r in live]}
    open(os.path.join(outdir, "reels.json"), "w", encoding="utf-8").write(json.dumps(doc, ensure_ascii=False, indent=1))

    me = base + "feed.xml" if base else "feed.xml"
    ent = []
    for r in live[:50]:
        i = item(r)
        body = (f'<p><a href="{_x(i["watchUrl"])}"><img src="{i["thumbnail"]["medium"]}" alt="{_x(r["title"])}" width="240"/></a></p>'
                f'<p>{_x(i["en"])}</p>' + (f'<p lang="kn">{_x(i["kn"])}</p>' if i["kn"] else "") + f'<p>{_x(i["credit"])}</p>')
        ent.append(f'<entry><id>tag:{CHANNEL.lower()},{r["date"]}:reel:{r["id"]}</id><title>{_x(r["title"])}</title><link rel="alternate" href="{_x(i["libraryUrl"])}"/>'
                   f'<link rel="related" href="{_x(i["watchUrl"])}"/><link rel="enclosure" type="image/jpeg" href="{i["thumbnail"]["high"]}"/>'
                   f'<published>{i["published"]}</published><updated>{i["published"]}</updated><author><name>{_x(CHANNEL)}</name></author>'
                   + (f'<category term="{_x(i["type"])}"/>' if i["type"] else "") + f'<category term="{_x(i["series"])}"/>'
                   f'<summary>{_x(i["en"] or r["title"])}</summary><content type="html">{_x(body)}</content></entry>')
    upd = live[0]["_iso"] if False else (_iso(live[0]) if live else datetime.datetime.utcnow().isoformat() + "Z")
    feed = (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en"><id>tag:{CHANNEL.lower()},2026:reels</id><title>{_x(CHANNEL)} reels</title>'
            f'<subtitle>Short reels from Kannada devotional talks of the Madhwa tradition. Newest first.</subtitle><link rel="self" type="application/atom+xml" href="{_x(me)}"/>'
            f'<link rel="alternate" href="{_x((base + "library.html") if base else "library.html")}"/><updated>{upd}</updated><author><name>{_x(CHANNEL)}</name></author>\n'
            + "\n".join(ent) + "\n</feed>\n")
    open(os.path.join(outdir, "feed.xml"), "w", encoding="utf-8").write(feed)
    return len(live)


_n_feed = _feeds(_pages_base(), os.path.join(ROOT, "docs"))


# ---- share pages: a small page per reel with its own title and picture, for WhatsApp and other apps -------------------
def _share_pages(base, outdir, make_cards):
    os.makedirs(os.path.join(outdir, "r"), exist_ok=True)
    os.makedirs(os.path.join(outdir, "share"), exist_ok=True)
    try:
        import share_cards
    except Exception:
        sys.path.insert(0, os.path.join(ROOT, ".work"))
        try:
            import share_cards
        except Exception:
            share_cards = None
    tn = {t["slug"]: t for t in talks}
    n = 0
    for r in [x for x in reels if x["live"]]:
        t = tn[r["slug"]]
        card = os.path.join(ROOT, "docs", "share", r["id"] + ".jpg")
        if make_cards and share_cards and not os.path.exists(card):
            try:
                share_cards.make_card(r["id"], r["title"], t["name"], r.get("kn", ""), CHANNEL)
            except Exception as e:
                print("  (no share card for", r["id"], ":", str(e)[:60] + ")")
        has = os.path.exists(card)
        if make_cards and share_cards and not os.path.exists(os.path.join(ROOT, "docs", "thumb", r["id"] + ".webp")):
            try:
                share_cards.make_thumb(r["id"])
            except Exception as e:
                print("  (no thumbnail for", r["id"], ":", str(e)[:60] + ")")
        if outdir != os.path.join(ROOT, "docs"):
            if has:
                shutil.copy2(card, os.path.join(outdir, "share", r["id"] + ".jpg"))
            tsrc = os.path.join(ROOT, "docs", "thumb", r["id"] + ".webp")
            if os.path.exists(tsrc):
                os.makedirs(os.path.join(outdir, "thumb"), exist_ok=True)
                shutil.copy2(tsrc, os.path.join(outdir, "thumb", r["id"] + ".webp"))
        desc = (r.get("en") or r["title"])[:200]
        img = (base + "share/" + r["id"] + ".jpg") if (base and has) else (f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg")
        me = (base + "r/" + r["id"] + ".html") if base else ""
        lib = "../library.html#play=" + r["id"]
        page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<link rel="icon" type="image/png" href="../img/icon-192.png"><title>{_h.escape(r["title"])} | {_h.escape(CHANNEL)}</title><meta name="description" content="{_h.escape(desc, quote=True)}">'
                f'<meta property="og:type" content="video.other"><meta property="og:site_name" content="{_h.escape(CHANNEL)}">'
                f'<meta property="og:title" content="{_h.escape(r["title"], quote=True)}"><meta property="og:description" content="{_h.escape(desc, quote=True)}">'
                f'<meta property="og:image" content="{_h.escape(img)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                + (f'<meta property="og:url" content="{_h.escape(me)}"><link rel="canonical" href="{_h.escape(me)}">' if me else "")
                + '<meta name="twitter:card" content="summary_large_image">'
                '<style>body{margin:0;font:16px/1.5 system-ui,sans-serif;background:#0e1319;color:#e9eef4;display:flex;min-height:100vh;align-items:center;justify-content:center;text-align:center;padding:20px}'
                'a{color:#f5a623}img{max-width:min(520px,92vw);border-radius:12px}.b{display:inline-block;margin:14px 6px;padding:12px 22px;border-radius:99px;background:#f5a623;color:#111;font-weight:700;text-decoration:none}</style>'
                f'<script>location.replace("{lib}")</script></head><body><div>'
                f'<p><img src="{_h.escape(img)}" alt=""></p><h1 style="font-size:22px">{_h.escape(r["title"])}</h1><p>{_h.escape(t["name"])}</p>'
                f'<a class="b" href="{lib}">Watch the reel</a><a class="b" style="background:none;border:1px solid #f5a623;color:#f5a623" href="{_h.escape(r["link"])}">Open on YouTube</a>'
                '</div></body></html>')
        open(os.path.join(outdir, "r", r["id"] + ".html"), "w", encoding="utf-8").write(page)
        n += 1
    keep = {r["id"] for r in reels if r["live"]}
    for sub_dir, ext in (("r", ".html"), ("share", ".jpg"), ("thumb", ".webp")):
        d = os.path.join(outdir, sub_dir)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(ext) and f[:-len(ext)] not in keep:
                    os.remove(os.path.join(d, f))
    return n


_n_share = _share_pages(_pages_base(), os.path.join(ROOT, "docs"), True)

# ---- About, Speakers and credits, Takedown and contact, Privacy ----------------------------------------------------------
sys.path.insert(0, os.path.join(ROOT, ".work"))
import site_pages


def _page_head(name, title, desc):
    url = (_site_base() + name) if _site_base() else ""
    h = [f'<meta property="og:type" content="website"><meta property="og:title" content="{_h.escape(title, quote=True)}"><meta property="og:description" content="{_h.escape(desc, quote=True)}">']
    if url:
        h.append(f'<link rel="canonical" href="{_h.escape(url)}"><meta property="og:url" content="{_h.escape(url)}">')
    return "\n".join(h)


_page_names, _n_speakers, _has_contact = site_pages.build(talks, reels, os.path.join(ROOT, "docs"), CHANNEL, cfg["channel"]["url"],
                                                          _site.get("contact_email", ""), _site.get("goatcounter", ""), _site_base(), _page_head)
if not _has_contact:
    print("  NOTE: no contact email is set (config.json: site.contact_email). The contact page points to the YouTube channel's About tab until you add one.")

# installable-app files for the standalone pages
open(os.path.join(ROOT, "docs", "sw.js"), "w", encoding="utf-8").write(open(os.path.join(ROOT, ".work", "sw_template.js"), encoding="utf-8").read().replace("__STAMP__", stamp))
open(os.path.join(ROOT, "docs", "manifest.webmanifest"), "w", encoding="utf-8").write(open(os.path.join(ROOT, ".work", "manifest_template.json"), encoding="utf-8").read().replace("__CHANNEL__", CHANNEL))
# ready-to-copy files for your own website (same pages, the explorer renamed explorer.html, plus a sitemap if the addresses are set)
_exp = os.path.join(ROOT, ".work", "site_export")
os.makedirs(_exp, exist_ok=True)
_lp = open(os.path.join(ROOT, "docs", "library.html"), encoding="utf-8").read().replace('href="index.html"', 'href="explorer.html"')
_strip = lambda x: re.sub(r'<link rel="(manifest|apple-touch-icon)"[^>]*>', "", x)
_with_explorer = bool(_site.get("explorer_url"))
if not _with_explorer:                                   # the website shows the library only: no Library | Explorer toggle
    _lp = re.sub(r'<nav class="site">.*?</nav>', "", _lp, flags=re.S)
open(os.path.join(_exp, "library.html"), "w", encoding="utf-8").write(_lp)
open(os.path.join(_exp, "index.html"), "w", encoding="utf-8").write(_lp)      # so the folder also works as https://site/reels/
_ep = os.path.join(_exp, "explorer.html")
if _with_explorer:
    open(_ep, "w", encoding="utf-8").write(_strip(open(OUT, encoding="utf-8").read().replace('href="index.html"', 'href="explorer.html"')))
elif os.path.exists(_ep):
    os.remove(_ep)
_te = os.path.join(_exp, "talks")
if os.path.isdir(_te):
    shutil.rmtree(_te)
shutil.copytree(os.path.join(ROOT, "docs", "talks"), _te)
for _f in glob.glob(os.path.join(_te, "*.html")):
    _t = open(_f, encoding="utf-8").read().replace("../index.html", "../explorer.html")
    open(_f, "w", encoding="utf-8").write(_t)
_feeds(_site_base() or _pages_base(), _exp)
_share_pages(_site_base() or _pages_base(), _exp, False)
for _pn in _page_names:
    shutil.copy2(os.path.join(ROOT, "docs", _pn + ".html"), os.path.join(_exp, _pn + ".html"))
# translated titles and descriptions (Telugu, Tamil, Hindi): only live reels, one small file per language
_live_ids = {r["id"] for r in reels if r["live"]}
for _out in (os.path.join(ROOT, "docs"), _exp):
    os.makedirs(os.path.join(_out, "i18n"), exist_ok=True)
    for _tf in glob.glob(os.path.join(ROOT, ".work", "i18n", "*.json")):
        if os.path.basename(_tf) == "kn.json":          # Kannada goes into the reels themselves (above)
            continue
        _td = json.load(open(_tf, encoding="utf-8"))
        _td = {k: {"title": v.get("title", ""), "desc": _trim(v.get("desc", ""), 300)} for k, v in _td.items() if k in _live_ids}
        json.dump(_td, open(os.path.join(_out, "i18n", os.path.basename(_tf)), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
_missing_tr = {os.path.basename(f)[:-5]: len(_live_ids - set(json.load(open(f, encoding="utf-8")))) for f in glob.glob(os.path.join(ROOT, ".work", "i18n", "*.json")) if not f.endswith("kn.json")}
if any(_missing_tr.values()):
    print("  NOTE: live reels without a translation (they show English):", _missing_tr)
_man = json.loads(open(os.path.join(ROOT, "docs", "manifest.webmanifest"), encoding="utf-8").read())
_man.update({"name": "Madhwa Reels — Quick Teachings", "short_name": "Madhwa Reels", "start_url": "./", "scope": "./",
             "description": "Short reels from Kannada devotional talks of the Madhwa tradition, in five languages."})
json.dump(_man, open(os.path.join(_exp, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.copy2(os.path.join(ROOT, "docs", "sw.js"), os.path.join(_exp, "sw.js"))
os.makedirs(os.path.join(_exp, "img"), exist_ok=True)
for _ic in ("icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
    shutil.copy2(os.path.join(ROOT, "docs", "img", _ic), os.path.join(_exp, "img", _ic))   # the tab icon every page links to (img/icon-192.png)
shutil.copy2(os.path.join(ROOT, "docs", "img", "icon-192.png"), os.path.join(_exp, "img", "icon-192.png"))
_note = f"""# Putting the reels on the website (generated by the build; do not edit)

This folder is the whole reels section as plain files. Copy ALL of it, keeping the folder structure, to one folder on the
website (for example /reels/). Nothing here needs a build step or a server program.

Library address (canonical): {_site.get("library_url") or "(not set: add site.library_url to config.json, then rebuild)"}
Contact email shown on the contact page: {_site.get("contact_email") or "(not set: add site.contact_email to config.json)"}
Reels in the library: {len([r for r in reels if r["live"]])}   Built: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}

## Files
- index.html and library.html: the same page (the library). Link the menu to the folder address; library.html must exist because
  the talk pages, share pages and footer link to it.
- about.html, speakers.html, contact.html, privacy.html: the pages visitors expect. Link them from the site footer.
- talks/<talk>.html: one page per talk. r/<id>.html: a tiny page per reel that makes WhatsApp links show the reel's title and
  picture and then opens the player. share/, thumb/ and img/: pictures (img/ holds the tab icon). reels.json and feed.xml: data and Atom feed.
- sitemap.xml: put its addresses in the site's sitemap (or submit it) and add "Sitemap: <its address>" to robots.txt.

## What the website must allow
1. Serve .html files as they are. If the site rewrites "/reels/about.html" to "/reels/about" that is fine only if both work.
2. A single-page app or service worker on the site must NOT answer /reels/* with its own home page. If the site's service worker
   has a navigation fallback, exclude /reels/ from it. These pages already work offline-free; they do not need the worker.
3. Referrer-Policy must NOT be "no-referrer". The player (YouTube) shows "Error 153" without a referrer. The default
   strict-origin-when-cross-origin is right.
4. If the site sends a Content-Security-Policy: img-src https://i.ytimg.com (and 'self', data:); frame-src https://www.youtube-nocookie.com;
   script-src and style-src must allow the inline scripts and styles in these pages ('unsafe-inline' or a nonce); connect-src is not needed.
5. Do not put these pages inside an iframe on another page: search engines then credit the wrong address.
6. The library installs as its own app (manifest.webmanifest + sw.js, scoped to this folder only, like the other
   sections of the site). The worker caches these pages for offline use and answers only inside this folder. No cookies.

## Updating
The daily job rebuilds this folder. Copy it over the old one (a new reel adds files; a removed reel disappears from the pages and
its r/ page). If site.deploy_command is set in config.json the daily job does that copy by itself.
"""
open(os.path.join(_exp, "README.md"), "w", encoding="utf-8").write(_note)
_urls = [u for u in (_site.get("library_url"), _site.get("explorer_url")) if u]
if _site_base():
    _urls += [_site_base() + _pn + ".html" for _pn in _page_names]
if _site_base():
    _urls += [_site_base() + "talks/" + sl + ".html" for sl in _talk_done]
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
