#!/usr/bin/env python3
"""One command for a new talk: check it is new, download it, scan it, look at it, get a transcript, and write the
brief an AI model (or a person) uses to shortlist the moments. Then it STOPS for your review.

Usage:
  python3 .work/new_talk.py <youtube-url> [--slug my-talk-day01] [--height 1080] [--force]
                            [--cookies-from-browser chrome] [--no-asr]

What it does, in order:
  1. Duplicate check: is this video already a source in docs/records/SOURCES.md, .sources/ or a reels.json?
     If so it says which and stops (use --force to go on anyway).
  2. Downloads the WHOLE talk (never a trimmed piece) and YouTube's Kannada and English captions into
     .sources/<slug>/ (source.mp4, source.kn.vtt, source.en.vtt).
  3. Scans every frame of the source for glitches (black flashes, "Missing File" cards, frozen frames).
  4. Writes .work/<slug>/review_frames.png: six frames across the talk. LOOK at it before anything else:
     who is on screen, and does it match the title? Never guess a speaker's name.
  5. Builds the transcript: YouTube captions if there are any, otherwise the local speech model from config.json
     (asr.backend), otherwise it tells you there is none.
  6. Writes .work/<slug>/shortlist_brief.md: the instructions for picking moments (hook first).

It never uploads, schedules, deletes or edits anything on YouTube.
"""
import argparse, glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
PY = sys.executable

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("url")
ap.add_argument("--slug")
ap.add_argument("--height", type=int, default=1080, help="largest video height to download (default 1080)")
ap.add_argument("--force", action="store_true", help="go on even if the talk was used before")
ap.add_argument("--cookies-from-browser", dest="cookies", help="for example chrome, when YouTube asks you to sign in")
ap.add_argument("--no-asr", action="store_true", help="do not run the speech model when there are no captions")
a = ap.parse_args()


def say(msg=""):
    print(msg, flush=True)


def run(cmd, **kw):
    return subprocess.run(cmd, text=True, **kw)


# ---- 1. which video, and has it been used? ---------------------------------------------------------------------
m = re.search(r"(?:v=|youtu\.be/|/shorts/|/live/)([A-Za-z0-9_-]{11})", a.url)
if not m:
    sys.exit("That does not look like a YouTube link (could not find the 11-character video id).")
vid = m.group(1)


def used_as():
    hits = []
    sm = os.path.join(ROOT, "docs", "records", "SOURCES.md")
    if os.path.exists(sm):
        for line in open(sm, encoding="utf-8"):
            if vid in line and line.startswith("| [") and "watch?v=" + vid in line:
                hits.append(re.match(r"\| \[([^\]]+)\]", line).group(1))
    for f in glob.glob(os.path.join(ROOT, ".sources", "*", "source.url")):
        if vid in open(f, encoding="utf-8").read():
            hits.append(os.path.basename(os.path.dirname(f)))
    for f in glob.glob(os.path.join(ROOT, ".work", "*", "reels.json")):
        if os.path.basename(os.path.dirname(f)) == "site_export":
            continue
        try:
            if vid in open(f, encoding="utf-8").read()[:3000]:
                hits.append(os.path.basename(os.path.dirname(f)))
        except OSError:
            pass
    return sorted(set(hits))


prev = used_as()
if prev:
    say(f"ALREADY USED: video {vid} is the source of: {', '.join(prev)}")
    say("New reels from a repeated talk are fine, but they must be NEW moments (see docs/guides/REEL_SPEC.md).")
    if not a.force:
        sys.exit("Stopping. Run again with --force to go on.")

# ---- 2. metadata and download ---------------------------------------------------------------------------------
ytdlp = [PY, "-m", "yt_dlp"] + (["--cookies-from-browser", a.cookies] if a.cookies else [])
say("Reading the video's details ...")
r = run(ytdlp + ["--skip-download", "--dump-single-json", "--no-warnings", a.url], capture_output=True)
if r.returncode != 0:
    sys.exit("yt-dlp could not read that video:\n" + r.stderr[-600:])
info = json.loads(r.stdout)
title, channel, dur = info.get("title", ""), info.get("channel") or info.get("uploader", ""), int(info.get("duration") or 0)
say(f"  title:    {title}\n  channel:  {channel}\n  length:   {dur // 60} min {dur % 60} s\n  uploaded: {info.get('upload_date', '')}")
if dur and dur < 240:
    say("  note: this is short (under 4 minutes). Check it really is a talk and not a clip.")

slug = a.slug or re.sub(r"[^a-z0-9]+", "-", re.sub(r"[^\x00-\x7f]", "", title.lower())).strip("-")[:40].strip("-") or f"talk-{vid[:6].lower()}"
src = os.path.join(ROOT, ".sources", slug)
work = os.path.join(ROOT, ".work", slug)
os.makedirs(src, exist_ok=True)
os.makedirs(work, exist_ok=True)
open(os.path.join(src, "source.url"), "w", encoding="utf-8").write(a.url.strip() + "\n")
mp4 = os.path.join(src, "source.mp4")
if os.path.exists(mp4) and os.path.getsize(mp4) > 1_000_000:
    say(f"Already downloaded: {mp4}")
else:
    say(f"Downloading the whole talk (up to {a.height}p) and its captions into .sources/{slug}/ ... this can take a while")
    fmt = f"bv*[height<={a.height}][ext=mp4]+ba[ext=m4a]/b[height<={a.height}][ext=mp4]/b[height<={a.height}]"
    r = run(ytdlp + ["-f", fmt, "--merge-output-format", "mp4", "-o", os.path.join(src, "source.%(ext)s"), a.url])
    if r.returncode != 0 or not os.path.exists(mp4):
        sys.exit("Download failed (see the message above). If YouTube asks you to sign in, add --cookies-from-browser chrome.")
# captions are fetched separately and a failure here never stops the run (YouTube sometimes rate-limits them)
for lang in ("kn", "en"):
    if os.path.exists(os.path.join(src, f"source.{lang}.vtt")):
        continue
    for attempt in (1, 2):
        run(ytdlp + ["--skip-download", "--write-auto-subs", "--sub-langs", lang, "--convert-subs", "vtt", "--ignore-errors",
                     "-o", os.path.join(src, "source.%(ext)s"), a.url], capture_output=True)
        if os.path.exists(os.path.join(src, f"source.{lang}.vtt")):
            break
    if not os.path.exists(os.path.join(src, f"source.{lang}.vtt")):
        say(f"  (no {lang} captions fetched; YouTube may not have them, or it rate-limited the request)")
json.dump({"url": a.url.strip(), "video_id": vid, "title": title, "channel": channel, "duration_s": dur, "description": (info.get("description") or "")[:600],
           "upload_date": info.get("upload_date", "")}, open(os.path.join(work, "talk.json"), "w", encoding="utf-8"), indent=1,
          ensure_ascii=False)

# ---- 3. glitch scan of the whole source ------------------------------------------------------------------------
say("Scanning every frame of the source for glitches ...")
scan = os.path.join(ROOT, ".tools", "glitch_scan.py")
if os.path.exists(scan):
    g = run([PY, scan, mp4], capture_output=True)
    out = (g.stdout or "").strip().splitlines()
    say("  " + ("clean" if g.returncode == 0 else "GLITCHES FOUND, no reel may be cut across these:"))
    if g.returncode != 0:
        for line in out[-12:]:
            say("    " + line)
    open(os.path.join(work, "glitch_scan.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
else:
    say("  (glitch_scan.py is not installed; run scripts/install.py)")

# ---- 4. a contact sheet to LOOK at ------------------------------------------------------------------------------
sheet = os.path.join(work, "review_frames.png")
if dur:
    stamps = [int(dur * f) for f in (0.05, 0.20, 0.38, 0.56, 0.74, 0.92)]
    sh = os.path.join(ROOT, ".tools", "frame_sheet.py")
    run([PY, sh, sheet] + [f"{mp4}@{t}" for t in stamps], capture_output=True)
    say(f"Frames to look at: {sheet}" if os.path.exists(sheet) else "  (could not make the frame sheet)")

# ---- 4b. does it look like the earlier talks, and does the title name a known speaker? ---------------------------
sc = os.path.join(HERE, "speaker_check.py")
if os.path.exists(sc):
    say("Checking the look and the speaker's name against earlier talks ...")
    r = run([PY, sc, slug], capture_output=True)
    for line in (r.stdout or "").strip().splitlines():
        say("  " + line)

# ---- 5. transcript ---------------------------------------------------------------------------------------------
kn = os.path.join(src, "source.kn.vtt")
tr = None
if os.path.exists(kn) and os.path.getsize(kn) > 2000:
    bt = os.path.join(HERE, "build_transcript.py")
    r = run([PY, bt, slug, title], capture_output=True)
    tr = os.path.join(work, "transcript.md")
    if r.returncode == 0 and os.path.exists(tr):
        say(f"Transcript from YouTube's captions: {tr}")
        say("  Captions are weak on verses and the English is a loose paraphrase: read, do not trust word for word.")
    else:
        tr = None
        say("  Could not build the transcript from the captions:\n" + (r.stderr or "")[-400:])
if tr is None:
    sys.path.insert(0, os.path.join(ROOT, ".tools"))
    try:
        from project_config import cfg
        backend = cfg.get("asr", {}).get("backend", "none")
    except Exception:
        backend = "none"
    if backend != "none" and not a.no_asr:
        say(f"No usable captions. Running the speech model ({backend}); this takes a few minutes ...")
        r = run([PY, os.path.join(HERE, "transcribe_talk.py"), slug])
        tr = os.path.join(work, "transcript_segments.md")
        if r.returncode != 0 or not os.path.exists(tr):
            tr = None
            say("  The speech model failed (see above).")
    else:
        say("No usable captions, and no speech model is set (asr.backend in config.json is 'none', or --no-asr).")
        say("  Without a transcript you cannot pick moments. Set up a recogniser (docs/guides/BUILD_GUIDE.md, section 4.5).")

# ---- 6. the brief for shortlisting -----------------------------------------------------------------------------
brief = os.path.join(work, "shortlist_brief.md")
open(brief, "w", encoding="utf-8").write(f"""# Shortlist brief: {title}

Talk: {a.url.strip()}  ({channel}, {dur // 60} min)
Slug: {slug}
Transcript to read IN FULL: {tr or '(none yet)'}
Speaker: NOT CONFIRMED. Do not guess. The owner confirms the speaker's name from the frames and the publisher's page.

## Task
Read the whole transcript, then pick the 5 to 7 best moments that STAND ON THEIR OWN. Write them to
.work/{slug}/candidates.md, best first.

## Rules (from docs/guides/REEL_SPEC.md and STYLE.md)
- Each moment is under 60 seconds (aim 35 to 57) and ends on a complete thought. Never start or end mid-sentence.
- Rank hook first: (1) a strong line in the first 2 to 3 seconds that makes a stranger stop (a vivid question, a
  surprising claim, a short quote); (2) one clear idea a viewer can use or feel (advice, comfort, an analogy, humour,
  a twist); (3) a clean ending on the punchline; (4) a clean transcript. Plot-only recaps come last.
- Skip passages that attack other traditions, communities or people.
- Verses and names: the transcript is machine text and often garbled. Never guess a word of a verse or a name. Give
  the meaning only, and write "[unclear]" in notes.
- If this talk was used before, the moments must be NEW ones.

## For each moment give
1. Start and end in seconds (rough; the cuts are moved onto real pauses later with dips.py and first_words.py)
2. The hook line (the exact first words)
3. A quote-led YouTube title (a short line the speaker or a character says; not "Why..." or "Don't..." openers)
4. A one-line takeaway for the description
5. Type: one of Lesson (advice to apply), Story (an episode), Analogy (a comparison or example), Humour, Glory (praise, doctrine, prayer). It is saved with the reel and drives the library's type filter
6. Risks: garbled words, a verse, anything sensitive

## After the shortlist
Owner reviews it, then: place cuts, write .work/{slug}/reels.json, check_spec.py, build, check_slug.py, frame sheet,
upload ONE reel for review if it is a new speaker or look, then the rest, then list_sched.py and
check_processing.py, then sources_add.py. See docs/guides/BUILD_GUIDE.md section 5.
""")

# ---- stop for review ------------------------------------------------------------------------------------------
say("\n" + "=" * 70)
say(f"READY FOR YOUR REVIEW: {slug}")
say("=" * 70)
say(f"1. LOOK at {sheet}")
say("   Who is speaking? Does it match the video title? If not sure, ask the owner. Never guess a name.")
say(f"2. Transcript: {tr or 'none; fix that first'}")
say(f"3. Give {brief} to an AI model (or follow it yourself) to get .work/{slug}/candidates.md")
say("4. Review the shortlist, then continue with docs/guides/BUILD_GUIDE.md section 5 (step 4: place the cuts).")
say("Nothing was uploaded or scheduled.")
