#!/usr/bin/env python3
"""Write today's reel as a message you can paste into a family WhatsApp group. It sends nothing.

Usage:  python3 .work/daily_share.py [--id VIDEO_ID] [--date YYYY-MM-DD] [--lang kn|en|both] [--copy] [--site-url BASE]

Takes the reel of the day (the same pick as the library and reels.json, India date), or the reel you name with --id, and
prints a short message: a greeting line, the reel's Kannada text (its own description, cut at a sentence), the title, and
the link. The link goes to a small page with the reel's own picture, so WhatsApp shows a proper preview; tapping it plays
the reel.

  --lang kn    (default) Kannada text, then the English title
  --lang en    English only
  --lang both  both texts
  --copy       also put the message on the clipboard (macOS pbcopy)
  --site-url   the address where the pages live (default: the shareUrl in reels.json, so GitHub Pages or your website)

You read it, edit it and send it yourself. Nothing is posted, scheduled or sent by this script.
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys
from urllib.request import urlopen

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--id")
ap.add_argument("--date")
ap.add_argument("--lang", choices=["kn", "en", "both"], default="kn")
ap.add_argument("--copy", action="store_true")
ap.add_argument("--site-url", default="")
a = ap.parse_args()

p = os.path.join(ROOT, "docs", "reels.json")
if not os.path.exists(p):
    sys.exit("docs/reels.json is missing: run .work/build_sources_graph.py first.")
d = json.load(open(p, encoding="utf-8"))
reels = d["reels"]
if a.id:
    r = next((x for x in reels if x["id"] == a.id), None)
    if not r:
        sys.exit(f"No public reel with id {a.id}.")
else:
    day = a.date or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date().isoformat()
    ids = sorted(x["id"] for x in reels)
    pick = ids[int(hashlib.sha256(day.encode()).hexdigest(), 16) % len(ids)]
    r = next(x for x in reels if x["id"] == pick)
    if day != (d.get("reelOfTheDay") or {}).get("date"):
        print(f"(note: reels.json was built for {(d.get('reelOfTheDay') or {}).get('date')}; the pick below is for {day})\n", file=sys.stderr)

url = r["shareUrl"]
if a.site_url:
    url = a.site_url.rstrip("/") + "/r/" + r["id"] + ".html"
elif not url.startswith("http"):
    sys.exit("The share link is relative because the pages' public address is unknown. Pass --site-url https://your-site/ .")

kn = (r.get("kn") or "").strip()
sent = re.split(r"(?<=[.?!।])\s+", kn)
short = ""
for s in sent:                                   # up to about 3 sentences, and at most about 260 characters
    if short and len(short) + len(s) > 260:
        break
    short = (short + " " + s).strip()
    if len(short) > 160:
        break
lines = ["🙏"]
if a.lang in ("kn", "both") and short:
    lines += [short, ""]
if a.lang in ("en", "both") or not short:
    en = (r.get("en") or "").strip()
    if len(en) > 240:                              # cut at the end of a sentence, not in the middle of a word
        cut = [m.end() for m in re.finditer(r"[.?!]\s", en[:240])]
        en = en[:cut[-1]].strip() if cut else en[:240].rsplit(" ", 1)[0] + "…"
    if a.lang != "kn" or not short:
        lines += [en, ""]
lines += [f"▶ {r['title']}", url]
msg = "\n".join(lines).strip()
print(msg)
if a.copy:
    try:
        subprocess.run(["pbcopy"], input=msg.encode("utf-8"), check=True)
        print("\n(copied to the clipboard)", file=sys.stderr)
    except Exception as e:
        print("\n(could not copy:", e, ")", file=sys.stderr)
