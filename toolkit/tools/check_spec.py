#!/usr/bin/env python3
"""Check a reel spec BEFORE building: .work/<slug>/reels.json.

Usage: python3 .tools/check_spec.py <slug> [NN ...]       (no NN = every reel)
Checks, per reel (FAIL stops a build, WARN is for your eyes):
  * start/end are numbers, the reel is under 60 s (WARN over 57 s)
  * every subtitle is [text, start, end] in clip-relative seconds, fits on ONE line (same test the builder uses),
    stays on screen at least 0.9 s, does not overlap the previous one, and ends before the clip does
  * the first subtitle starts within 1 s (the hook should be on screen at once), and the first line is not a filler word,
    a lead-in, a stub of fewer than 3 words, an over-long line or a repeat of the title (WARN: the channel's own numbers do
    not show that questions, quotes or short lines win, so only objective weak spots are flagged)
  * the title fits on one line
  * description_kn, when present, is pure Kannada (no Latin letters, emoji or links) and well-formed script
  * caption has title, description and hashtags; WARN if the description has no "Takeaway:" or no credit/"Full talk:"
Exit code 1 if any FAIL.
"""
import json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from overlays_lib import en_sub_fits, render_title_line  # noqa: E402
from kannada_check import orthography_errors  # noqa: E402
from project_config import cfg  # noqa: E402

slug = sys.argv[1]
want = {int(x) for x in sys.argv[2:]}
spec = json.load(open(os.path.join(ROOT, ".work", slug, "reels.json"), encoding="utf-8"))
fails = warns = 0
nums = set()
for r in spec["reels"]:
    n = r.get("num")
    if want and n not in want:
        continue
    tag = f"reel {n:02d}" if isinstance(n, int) else "reel ?"
    f, w = [], []
    if n in nums:
        f.append("duplicate reel number")
    nums.add(n)
    try:
        dur = float(r["end"]) - float(r["start"])
        if dur <= 0 or dur >= 60:
            f.append(f"length {dur:.1f}s (must be over 0 and under 60)")
        elif dur > 57:
            w.append(f"length {dur:.1f}s is close to the 60 s limit")
    except Exception:
        f.append("start/end missing or not numbers")
        dur = 0
    prev_end = 0.0
    subs = r.get("subs") or []
    if not subs:
        f.append("no subtitles")
    for i, s in enumerate(subs, 1):
        try:
            text, a, b = s[0], float(s[1]), float(s[2])
        except Exception:
            f.append(f"subtitle {i} is not [text, start, end]")
            continue
        if not en_sub_fits(text):
            f.append(f"subtitle {i} too long for one line: {text!r}")
        if b - a < 0.9:
            f.append(f"subtitle {i} on screen only {b - a:.2f}s (min 0.9): {text!r}")
        if a < prev_end - 0.02:
            f.append(f"subtitle {i} overlaps the previous one ({a:.2f} < {prev_end:.2f})")
        if dur and b > dur + 0.02:
            f.append(f"subtitle {i} ends at {b:.2f}s, after the clip ends ({dur:.2f}s)")
        prev_end = b
    if subs and float(subs[0][1]) > 1.0:
        w.append(f"first subtitle starts at {float(subs[0][1]):.1f}s; put the hook on screen at once")
    if subs:
        # the hook: only objective weak spots (the channel's own numbers do not show that questions, quotes or short lines win)
        first = str(subs[0][0]).strip()
        words = re.sub(r"[^\w' ]", " ", first.lower()).split()
        if words and words[0] in ("so", "now", "and", "then", "but", "well", "okay", "ok", "also", "see", "namaste", "namaskara", "welcome", "today", "next"):
            w.append(f"hook: the first line opens with a filler word ({words[0]!r}): start on the strongest sentence instead")
        if re.match(r"(in this|this is|let us|let's|we will|i will|i am going to|here we|as we|continuing)\b", first.lower()):
            w.append("hook: the first line is a lead-in, not an idea; start where the point begins")
        if len(words) < 3:
            w.append(f"hook: the first line is only {len(words)} word(s): {first!r}; it must say something on its own")
        elif len(first) > 60:
            w.append(f"hook: the first line is {len(first)} characters; a stranger reads about 3 words a second, so cut it")
        if len(subs) > 1 and str(subs[1][0]).strip().lower() == first.lower():
            w.append("hook: the first two lines are identical")
        if first.lower() in (str(r.get("title_lead", "") + " " + r.get("title_main", "")).lower().strip(), ):
            w.append("hook: the first line only repeats the on-screen title; use the next sentence")
    try:
        render_title_line(tempfile.mkdtemp(), r["title_lead"], r["title_main"])
    except Exception as e:
        f.append(f"title: {e}")
    cap = r.get("caption") or {}
    for k in ("title", "description", "hashtags"):
        if not cap.get(k):
            f.append(f"caption.{k} is empty")
    kn = cap.get("description_kn", "")
    if kn:
        if re.search(r"[A-Za-z]", kn):
            f.append("description_kn contains Latin letters (pure Kannada only; no links)")
        if re.search(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]", kn):
            f.append("description_kn contains an emoji")
        e = orthography_errors(kn)
        if e:
            f.append(f"description_kn script errors ({len(e)}): {e[:2]}")
    d = cap.get("description", "")
    if d and "Takeaway:" not in d:
        w.append('description has no "Takeaway:" line')
    if d and "Full talk:" not in d:
        w.append('description has no "Full talk:" link')
    base = cfg.get("base_hashtag", "")
    if base and cap.get("hashtags") and not cap["hashtags"].startswith(base):
        w.append(f"hashtags should start with {base}")
    for m in f:
        print(f"FAIL {tag}: {m}")
    for m in w:
        print(f"WARN {tag}: {m}")
    if not f and not w:
        print(f"OK   {tag}: {dur:.1f}s, {len(subs)} subtitles")
    fails += len(f)
    warns += len(w)
print(f"\n{fails} failures, {warns} warnings")
sys.exit(1 if fails else 0)
