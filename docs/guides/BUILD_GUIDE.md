# Build guide: from an empty folder to scheduled reels

This guide is written so that a person, or an AI model working for a person,
can set up the whole toolchain and publish a first reel. The working scripts
are in `toolkit/` and are installed by `scripts/install.py`; the quickest path
is the **Quick start in `GETTING_STARTED.md`**. This guide explains what each script
does, with the exact numbers and commands the working version uses, so you can
adapt it, check it, or rebuild a part of it.

Read in this order: `README.md`, `GETTING_STARTED.md`, `STYLE.md` (how a reel looks),
`GUARDRAILS.md` (what is never done), this guide, then `REEL_SPEC.md`
(the data file each reel is built from).

## 1. What you need

| Need | Notes |
|---|---|
| macOS or Linux, 8 GB RAM or more | Building a 40-second reel takes about 15-20 seconds. Local speech recognition is heavier (a 1-hour talk takes 2-5 minutes). |
| `ffmpeg` and `ffprobe` with `libx264` and `aac` | **No `drawtext` filter is needed.** All text is drawn as transparent PNGs and overlaid. |
| Python 3.10 or newer | Use one virtual environment for the builder (with Pillow) and a second, isolated one for the YouTube uploader. |
| Pillow built with **libraqm** | Required for correct Kannada letter shaping. Check with `python -c "from PIL import features; print(features.check('raqm'))"`; it must print `True`. |
| `yt-dlp` | Downloads talks. Use `--cookies-from-browser chrome` when YouTube asks for a sign-in. |
| Google API libraries | `google-api-python-client`, `google-auth-oauthlib`, `google-auth`. |
| Fonts (free, SIL Open Font License) | **Noto Sans** (variable font, Bold instance) for English and **Noto Sans Kannada Bold** for Kannada. The licence forbids nothing here, but keep the font files out of the repository anyway. |
| A channel icon (square, 160x160 or larger) | Used in the watermark. |
| A Kannada speech recogniser (optional) | Only for talks whose YouTube captions are missing or poor. We used AI4Bharat IndicConformer (Kannada). Any recogniser that returns timed segments works. |

## 2. Folder layout

Create this next to `README.md`. Everything starting with a dot is kept out of
Git (`.gitignore` already lists it), because it is large, private or not ours
to publish.

```
README.md  docs/                      <- the repository (tracked)
.sources/<slug>/source.mp4            <- the whole downloaded talk
.sources/<slug>/source.kn.vtt         <- YouTube Kannada captions, if usable
.sources/<slug>/source.en.vtt         <- YouTube English captions (rough guide only)
.work/<slug>/reels.json               <- the spec: one entry per reel (REEL_SPEC.md)
.work/<slug>/transcript_segments.json <- local ASR output, if used
.work/<slug>/candidates.md            <- the ranked shortlist of moments
.reels/<slug>/<slug>_NN_<topic>.mp4   <- finished reels (+ .caption.txt beside each)
.tools/                               <- the build and check scripts (section 4)
.assets/                              <- watermark.png, channel icon, fonts/
.upload/                              <- uploader, client_secret.json, token.json, ledger, log
```

`<slug>` is a short kebab-case name for one talk, for example
`kallapura-sundarakanda-day03`. A reel is named `<slug>_NN_<topic>.mp4`, where
`NN` is a two-digit number assigned once and never reused or renumbered.

## 3. The one-time channel setup (YouTube upload)

Do this once, signed in as the account that owns the channel.

1. In Google Cloud Console create a project. Enable **YouTube Data API v3**
   and **YouTube Analytics API**.
2. OAuth consent screen: user type External, add your own Google account as a
   test user. No need to publish the app.
3. Credentials: create an **OAuth client ID of type Desktop app**, download the
   JSON and save it as `.upload/client_secret.json`.
4. The uploader requests two scopes:
   - `https://www.googleapis.com/auth/youtube` (upload, and change privacy,
     schedule or description of a video you already uploaded; the narrower
     `youtube.upload` scope cannot update a video);
   - `https://www.googleapis.com/auth/yt-analytics.readonly` (read only:
     retention, traffic sources, audience).
5. The first run opens a browser, you pick the channel account, and a
   `.upload/token.json` is saved. While the Google app is in **Testing**
   status the token expires after about a week, so the browser sign-in reopens
   by itself now and then. That is normal.
6. **Never commit** `client_secret.json`, `token.json`, browser cookies or the
   upload ledger. If one is ever exposed, reset it in the Cloud Console.
7. Quota: a fresh project allows about 10,000 units a day and an upload costs
   about 1,600, so plan on at least 6 uploads a day and ask for more quota if
   you need it. Reading analytics is cheap.

## 4. The scripts (already in `toolkit/`)

These are installed into `.tools/` (builder and checks), `.upload/` (YouTube),
`.assets/` (watermark maker) and `.work/` (small helpers) by
`python3 scripts/install.py`. Settings that belong to your channel (name, URL,
icon, title suffix, publishing slots, time zone, speech recogniser) are read
from `config.json` by `.tools/project_config.py`; nothing is hard-wired.
The descriptions below say what each script does so you can check or change it.

| In `toolkit/` | Installed as | Contains |
|---|---|---|
| `toolkit/tools/` | `.tools/` | `reel_builder.py`, `overlays_lib.py`, `check_slug.py`, `check_spec.py`, `glitch_scan.py`, `kannada_check.py`, `frame_sheet.py`, `asr_backend.py`, `project_config.py` and the older caption-based helpers |
| `toolkit/upload/` | `.upload/` | `youtube_upload.py`, `upload_batch.py`, `SETUP.md` |
| `toolkit/assets/` | `.assets/` | `make_watermark.py` |
| `toolkit/work/` | `.work/` | `dips.py`, `first_words.py`, `transcribe_talk.py`, `sources_add.py`, `list_sched.py`, `channel_stats*.py`, `build_sources_graph.py` and the other helpers |

Always run these with the same Python that `scripts/doctor.py` reported (the
virtual environment from the Quick start). The uploader needs the Google
libraries, which `python3 scripts/install.py --venv` puts in `.upload/.venv`;
`upload_batch.py` uses that environment automatically.

### 4.1 Overlay renderer: `.tools/overlays_lib.py`

All drawing is done with Pillow on a transparent 1080 x 1920 RGBA canvas.

| Constant | Value |
|---|---|
| Canvas | `W, H = 1080, 1920` |
| Accent colour (saffron) | `#F5A623` |
| Subtitle baseline | `SUB_Y = 1560` (subtitle pill top is `SUB_Y - 18`) |
| Title | single line, **Noto Sans Bold**, starts at 38 px and shrinks to 32 px if needed; if it still does not fit in `W - 180` pixels, **raise an error** (shorten the title). `TITLE_TOP = 8`. |
| Title colours | lead text white, key phrase saffron. Dark rounded band behind it (black, alpha 140, corner radius 16, 30 px side padding). A 2 px offset black shadow under the text. |
| Subtitles | one line, Noto Sans Bold 46 px, white, in a rounded pill (black, alpha 160, corner radius 22, padding 30 px sides and 14 px top and bottom), 2 px offset shadow. Maximum text width `W - 150`. **Never wrap**: if a line is wider, the build fails. |
| Kannada text | never burned into the picture on the current look. It goes in descriptions and hashtags. (An older bilingual look drew Kannada 46 px above English; the code can still do it but it is not used.) |

Functions: `render_title_line(outdir, lead, main) -> png path`,
`render_sub_en(outdir, idx, text) -> png path`,
`en_sub_fits(text) -> bool`, and
`crop_reframe_filter(src_label, crop_w, crop_h, crop_x, crop_y=0, fill_mode)`.

**The reframe filter** turns the 1920 x 1080 source into 1080 x 1920. With
`fill_mode="dark"` (what the channel uses now) it is exactly:

```
color=c=0x0b0f14:s=1080x1920:r=25[reframe_bg];
[scaled]crop={crop_w}:{crop_h}:{crop_x}:{crop_y},scale=1080:-2[reframe_sharp];
[reframe_bg][reframe_sharp]overlay=0:0:shortest=1[reframed];
```

The picture sits at the **top** of the frame (most headroom above the
speaker), and the plain dark colour fills below it, where the subtitles and
watermark sit. `fill_mode="mirror_blur"` is the older option: a blurred,
darkened copy of the whole frame fills the margin instead.

`crop_x` has **no default**. It depends on where the speaker sits in each
talk's camera framing, so derive it for every talk (section 5, step 4).

### 4.2 Reel builder: `.tools/reel_builder.py`

Usage: `python .tools/reel_builder.py <slug> [NN ...]` (no `NN` builds all).
It reads `.work/<slug>/reels.json` (see `REEL_SPEC.md`) and, per reel:

1. **Cut** the clip from the source, frame-accurate:
   `ffmpeg -ss <start> -i source.mp4 -t <end-start> -c:v libx264 -preset fast -crf 16 -c:a aac -b:a 192k -ar 48000 clip.mp4`
   (`-ss` before `-i`, re-encoded, so the cut is exact).
2. **Reframe** with the filter above (first `[0:v]scale=1920:1080[scaled]`).
3. **Render** the title PNG and one subtitle PNG per subtitle line.
4. **Composite** with ffmpeg `overlay`: title over the whole reel, each
   subtitle with `enable='between(t,<start>,<end>)'`, then the watermark.
5. **Fade** the final picture in and out over `FADE = 0.2` seconds
   (`fade=t=in:st=0:d=0.2,fade=t=out:st=<dur-0.2>:d=0.2`) and the audio the same
   way (`afade`). Fading the final composited frame makes title, subtitles
   and watermark fade together.
6. **Encode:** `-c:v libx264 -profile:v high -pix_fmt yuv420p -r 30 -b:v 6M -maxrate 8M -bufsize 12M -c:a aac -b:a 192k -ar 48000 -movflags +faststart`.
7. **Write** `.reels/<slug>/<slug>_NN_<topic>.mp4`, a sidecar
   `<same name>.caption.txt` (format below) and `.work/<slug>/subs_NN.json`
   (the subtitle texts, for the spelling check).
8. **Refuse** to build (hard fail) if: the reel is 60 s or longer; a subtitle
   or title does not fit on one line; the Kannada text fails the orthography
   check; the cut range contains a glitch.
9. **Report** the leading and trailing quiet of the *finished* file
   (`ffmpeg -af silencedetect=noise=-30dB:d=0.1`), then run a glitch scan of
   the finished file. A tail with 0.1-0.8 s of quiet and no flagged frames is
   the target.

**Watermark** (`.assets/watermark.png`, 1080 x 1920 transparent): the channel
icon (48 px square) to the left of the full channel URL in 30 px Noto Sans
Bold white, in a dark rounded pill, centred, with text at about `y = 1700`.
Generate it once with a small script (`make_watermark.py`) and look at it on a
real frame before using it. Optional spec keys: `lower_shift` lifts subtitles
and watermark together; `reframe: "fit"` is for sources that are not 16:9.

**Caption sidecar format** (`*.caption.txt`):

```
TITLE
<title>

DESCRIPTION
<English description>

<Kannada description>

HASHTAGS
<English hashtags> <Kannada hashtags>
```

### 4.3 Checks

| Script | What it must do |
|---|---|
| `.tools/glitch_scan.py <video> [--start S --end E] [--fps 5]` | Sample frames at 5 fps (`ffmpeg signalstats`: average luma, saturation, frame-to-frame difference). Flag any run of 0.4 s or more that is **far from the video's usual brightness and colour** (black or solid flashes, "Missing File" or "Media Offline" cards, frozen title cards), and any **frozen** run of 1.5 s or more (almost no change from frame to frame; a live speaker never freezes). Exit code 1 if anything is flagged. Run it on the **whole source** once after download and on every **finished reel**. |
| `.tools/check_slug.py <slug> [NN ...]` | For each reel: size 1080 x 1920; shorter than 60 s; English spelling (a dictionary plus a list of confirmed Sanskrit and Madhwa spellings, `sanskrit_terms.py`); the cut is not inside a caption sentence; the trailing quiet of the finished file. Exit 1 on any FAIL. |
| `.tools/kannada_check.py` | `orthography_errors(text)`: a hard fail for broken Kannada script: stray Latin letters, a word starting with a dependent sign, two vowel signs in a row, a doubled virama, a virama followed by a vowel sign. These render as dotted circles on screen. Optionally warn on words that never appear in the speaker's own captions. |
| `.tools/check_spec.py <slug> [NN ...]` | Validates `.work/<slug>/reels.json` **before** building: length under 60 s, every subtitle on one line (the builder's own test) and on screen 0.9 s or more, no overlaps, the title on one line, `description_kn` pure Kannada with no emoji or links, caption fields present. FAIL stops you; WARN is advice. |
| `.tools/frame_sheet.py out.png reel.mp4@9 ...` | Put one frame from each reel (`file@seconds`) side by side in one image, so a person can see title, subtitle, watermark and the face at a glance. |

Always **look** at a frame sheet and **listen** to the start and end of the
first reel of any new talk. Passing numbers alone have been wrong before.

### 4.4 Cut-point tools

A cut must start and end in a real pause so a reel never begins or ends in
the middle of a word. Captions can be off by up to a second, so measure the
audio.

| Script | What it must do |
|---|---|
| `.work/dips.py <slug> <from_s> <to_s> [dB]` (example output: `738.17(-30), 738.81(-19)`; a flat stretch of silence prints once, as `3.45-4.16(-153, flat)`) | Compute short-window loudness (10 ms) of the talk's audio between the two times and list the instants that are at least 18 dB below the loudest point of the window, as `time(-dB)`. The best cut points we used were 25-35 dB down. Pick a start at the **end** of a pause and an end **inside** a pause. |
| `.work/first_words.py <slug> <seconds> <t> [t ...]` | Run speech recognition on the `<seconds>`-long audio window starting at each `t` and print the words. Check the first words after each start and the last words before each end (use `t = end - 3`) to confirm the cut keeps whole words. |
| `.tools/pauses.py`, `cut_inspect.py`, `clip_cutter.py` | Earlier, caption-based versions of the same idea (silencedetect plus caption boundaries). The two tools above superseded them. |
| `.tools/vtt2txt.py <file.vtt> [chunk_s]` | Turn a caption file into text chunks tagged with start seconds, to read a whole talk quickly. |

### 4.5 Transcripts

*Speech recogniser:* choose it in `config.json` -> `asr.backend`.
`"none"` runs everything with empty text (for a dry run). `"indic-conformer"`
uses AI4Bharat's open IndicConformer from Hugging Face (MIT licence, 22 Indian
languages including Kannada; set `asr.language` to `kn`): run
`pip install -r requirements/asr.txt`; the first run downloads about 2.5 GB,
and a long talk takes a while on a laptop (not tested here on a machine
without a GPU for a whole talk). `"pipeline"` loads your own module from
`asr.pipeline_path`. Then `python3 .work/transcribe_talk.py <slug>` writes the
timed segments (about 10 s each, cut at the quietest nearby point), and
`--dry-run` tests the chunking without a recogniser.

* **Default:** YouTube's own captions (`yt-dlp --write-auto-subs --sub-langs kn,en`).
  Good for ordinary Kannada speech, weak for verses.
* **Use a local Kannada recogniser instead** when the captions are missing or
  the English is a bad machine translation (it happened for several talks).
  Write `.work/<slug>/transcript_segments.json` as a list of
  `{"id", "t0", "t1", <text fields>}`, about 10 s per segment; we kept two
  decodes per segment (`ctc`, `rnnt`) and compared them where a word was in
  doubt. Also write a readable `transcript_segments.md` with `[mm:ss]` stamps.
* The recogniser is **noisy**: names and verses are often garbled. Never guess
  them. Show verses by their meaning, and say "[unclear]" in your notes.
* **Reading a noisy transcript, worked example.** A segment may read, roughly,
  `ಗಂಗೆ ಪ್ರವಾಹ ಜೋರಾಗಿ ಬಂದಾಗ ಸಣ್ಣ ಪುಟ್ಟ ಹುಲ್ಲು ... ಬಗ್ಗಿಬಿಡತ್ತೆ ... ದೊಡ್ಡ ದೊಡ್ಡ ಮರಗಳು ... ಬುಡ ಸಮೇತ ಕಿತ್ಕೊಂಡು ಹೋಗತ್ತೆ`
  ("when the Ganga floods, small grass bends ... big trees are uprooted"). The
  first 2-3 seconds of that segment were garbled, so the reel started at the
  first clear phrase (found with `dips.py`, confirmed with `first_words.py`).
  A Sanskrit fragment in the middle was unclear, so the subtitle carried only
  the meaning of the clear sentences. Where the `ctc` and `rnnt` readings of a
  segment differ, treat that word as unsure. Read the whole talk before picking
  moments, and have a person who knows the language confirm the first reel.

### 4.6 Uploader: `.upload/youtube_upload.py` and `.upload/upload_batch.py`

`youtube_upload.py <reel.mp4> --schedule-daily` must:

* Authorise as in section 3 and cache `token.json`.
* Parse the `.caption.txt` sidecar into title, description and tags
  (hashtags without `#`, at most 40; hashtags are also appended to the
  description).
* Add ` #Shorts` to the title if missing.
* Upload with a **resumable** media upload. Video resource: `snippet`
  (title, description, tags, `categoryId` `"22"`) and `status`
  (`selfDeclaredMadeForKids: false`). To schedule, set `privacyStatus` to
  `private` and `publishAt` to an ISO timestamp with the `+05:30` offset;
  YouTube then publishes the video by itself, so the computer can be off.
* Pick the next free slot (below), record it in `.upload/schedule_ledger.json`,
  and print `Video ID: <id>` and `scheduled for YYYY-MM-DD HH:MM`.
* Other switches the project uses: `--next-slot` (print the next free slot),
  `--set-privacy ID --privacy public|unlisted|private`,
  `--update-description ID --caption file.caption.txt`,
  `--reschedule-pending preview|apply`, and `--delete ID` (only for a video
  the owner has named, with its id and title confirmed first).

`upload_batch.py <slug> NN [NN ...]` uploads the listed reels one after
another, appends `slug<TAB>NN<TAB>video_id<TAB>go-live time` to
`.upload/upload_log.tsv`, and **stops at the first failure** (for example a
quota error).

**Slots.** Two reels a day, one reel per slot, in India time (IST, UTC+05:30).
Reels published up to 6 January 2027, 6 AM used 6 AM and 6 PM; from 6 January
2027, 1 PM the slots are **1 PM and 7 PM** (set `DAILY_SLOTS_IST = ((13, 0), (19, 0))`), because the
audience is most active 6-9 PM and very quiet 12-8 AM. The "next free slot"
function must (a) never return a slot already booked, counting both the
channel's own scheduled videos and the local ledger (YouTube's list lags
behind a just-scheduled video), and (b) **append to the end of the queue**:
never slot a new reel in front of ones already booked.

### 4.7 Records and analytics (read-only helpers in `.work/`)

| Script | What it does |
|---|---|
| `sources_add.py <slug>` | Adds one row per uploaded reel to `docs/records/SOURCES.md` from the upload log and `reels.json`, and refreshes the "Last published / scheduled through / next free slot" header line. |
| `sources_sync_public.py` | Turns "goes live DATE" rows into plain dates once a reel is public. |
| `build_sources_graph.py` | Reads `docs/records/SOURCES.md` plus the latest analytics (`channel_stats.py 2026-10-01 > .work/channel_stats_all.txt`) and writes `docs/index.html`, the **GitHub Pages home page**: one self-contained file (no external scripts) with three views (a collapsible tree *series → talk → reels*, a timeline scatter of views against date, and a sortable table), filters (series, public or scheduled, minimum views, colour and size by series, status, views, shares, likes or subscribers), search, a detail panel with thumbnail and retention numbers, a light and dark theme and shareable `#` links. It also refreshes the Mermaid overview between `<!-- graph:start -->` and `<!-- graph:end -->` in `SOURCES.md` and keeps `docs/sources_graph.html` as a redirect. The HTML shell lives in `.work/graph_template.html`. Run it after `sources_add.py` (which calls it) and after a fresh stats pull. Pages is switched on once in the repository settings (Source: `main`, folder `/docs`); `docs/.nojekyll` keeps GitHub from processing the folder. |
| `library_template.html` / `docs/library.html` | The **reel library**, built by the same script: one collection of cards, each with the reel's real frame (best first by default), with search, sort (most viewed, newest, oldest, most shared, surprise me) and series filters; reels not yet public wait in a "Coming soon" row. Hovering a card plays the reel in YouTube's embedded player (muted, looping, a sound button on the card); on a phone the first tap plays and the second opens YouTube. A link such as `library.html#play=<video id>` starts one reel. It only works from a web address (GitHub Pages or a local `python3 -m http.server`), not from a file opened off disk, because YouTube refuses to embed into pages with no web address. |
| `embed_fix.py [--apply]` | Lists public reels whose YouTube setting forbids embedding (the library cannot play those) and, with `--apply`, turns embedding on. Nothing else about the video changes. `embeddable_check.py` only counts. |
| `make_explorer_preview.py` | Takes the README pictures (`docs/img/`) of the explorer and the library with headless Chrome; the graph build runs it. |
| `daily_share.py [--lang kn\|en\|both] [--id ID] [--copy]` | Writes today's reel (the reel of the day) as a message with the Kannada text, the title and a link, ready to paste into a family WhatsApp group. It sends nothing. |
| `share_cards.py` | Makes the 1200 x 630 preview picture of each reel (its frame, title, first Kannada line, talk and channel) in `docs/share/`. The build uses it. |
| `reel_health.py` | Asks YouTube whether every reel shown as public still is, is processed, and can be embedded. Writes `.work/reel_health.json`; the build then leaves out deleted or private reels (pages, feed, share pages) and sends a reel with embedding off to YouTube instead of the pop-up. The daily job runs it and warns. Fix embedding with `embed_fix.py --apply`. |
| `site_pages.py` | (used by the build) Makes the About, Speakers and credits, Takedown and contact, and Privacy pages. The speakers page comes from the data; the other three read editable text in `.work/site_pages/`. Set `site.contact_email` in `config.json` for the contact address. |
| `loudness_check.py <slug> [NN] [--fix]` / `--report` | Measures each reel's loudness (LUFS) and true peak. Warns about a reel quieter than 1.5 LU below the -14 LUFS target (YouTube turns loud reels down but never turns quiet ones up) or with a clear peak over +1 dBTP. `--fix` re-encodes only the audio of an un-uploaded reel (original kept). |
| `playlists.py [--apply] [--max-units N] [--max-desc-units N]` | One public YouTube playlist per talk and one per series with several talks, reels added in order, and a line linking them in each reel's description (just above the hashtags; title, tags and publish time untouched). Safe to repeat. YouTube's daily quota (about 50 units per action) and its limit on creating playlists mean a backlog is done over several days; the daily job continues it. |
| `finish_talk.py <slug> [NN ...] [--upload none\|review\|all]` | The second half in one command: repeated-moment check, spec check, build, checks, a frame sheet, optional upload (scheduled, never at once), the schedule read back live, and the records. With `--upload review` it uploads reel 1 only and stops, for a new speaker or look. |
| `dup_moments.py <slug>` | Flags reels whose time range overlaps one already cut from the same video, or whose subtitles repeat another reel's wording. |
| `speaker_check.py <slug>` | Warns when a talk looks unlike the earlier talks of its series (camera, stage, colours; it cannot recognise faces) or when the title names no speaker already credited. A person still confirms the speaker. |
| `refresh_site.py [--no-push]` | The daily job: pulls fresh numbers, marks reels that went public, rebuilds the pages, checks for stuck uploads, warns when fewer than 3 days of reels are scheduled, backs up and pushes. |
| `new_talk.py <url> [--slug S] [--force]` | One command for a new talk: duplicate check, download, glitch scan, frame sheet, transcript and a shortlist brief, then it stops for review. Nothing is uploaded. |
| `check_processing.py [--all]` | Lists videos stuck in YouTube's processing (no duration, no thumbnail). Fix a stuck one by re-uploading it with `youtube_upload.py <reel.mp4> --replace <old id> --yes`. |
| `list_sched.py` | Lists every scheduled video with its publish time, read live from YouTube. Use it before saying anything about the schedule. |
| `daily_counts.py YYYY-MM` | Reels per day for a month, to spot gaps. |
| `channel_stats.py` | Per public reel: views, average view duration and percentage, likes, comments, shares, subscribers gained (YouTube Data API plus Analytics API). |
| `channel_stats2.py`, `pace_check.py`, `title_patterns.py` | Traffic-source split, views by publishing week, and median views by title pattern. |
| `retitle.py` | Changes only the title of listed videos (keeps description, tags and schedule). |

Analytics lag by about a day, so numbers read here run behind Studio.

## 5. The runbook: one talk, start to finish

**Shortcut for steps 1 to 3 and the frame look:** `python3 .work/new_talk.py <youtube-url>` checks the talk is new,
downloads it and its captions, scans it for glitches, makes a sheet of six frames to look at, builds the
transcript, writes the shortlist brief, and then stops for your review. It never uploads anything. The steps below
are what it does, in case you need to run one by hand.

1. **Link.** The owner gives a YouTube link. Check it is not already used
   (`grep` the link in `docs/records/SOURCES.md` and the spec files).
2. **Download the whole talk**, never a piece (add `--cookies-from-browser chrome`
   only if YouTube asks you to sign in; it reads your browser's login, so use your own):
   `yt-dlp -f "bv*[height<=1080]+ba/b[height<=1080]" --merge-output-format mp4 -o .sources/<slug>/source.mp4 <url>`.
   Add `--write-subs --write-auto-subs --sub-langs kn,en` if you want captions.
   Run `glitch_scan.py` on the whole file.
3. **Transcript** (section 4.5). Read **all** of it.
4. **Look at the frames before building.** Take frames at several minutes
   (`ffmpeg -ss T -i source.mp4 -frames:v 1 ...`) and a cropped preview with
   the candidate `crop_x`. Find the speaker's face-centre x with a grid
   (`-vf drawgrid=w=100:h=100:t=1:c=yellow@0.5`) and set
   `crop_x = face_center_x - crop_w // 2`. Keep the head fully in frame, and
   keep the crop above any watermark or banner burned into the source
   (`crop_h` stops the crop there). **Show the owner the frames and wait for
   a yes** on the first reel of any new speaker, camera or look.
5. **Pick the moments** (`REEL_SPEC.md`, section "Picking moments"). Seven per
   talk is the usual count.
6. **Place the cuts** with `dips.py`, then confirm the words with
   `first_words.py` at every start and every end.
7. **Write the spec** `.work/<slug>/reels.json` (start from `examples/reels.example.json`). Generating it from a small
   Python script (one script per talk) keeps wording consistent. Then run
   `python3 .tools/check_spec.py <slug>`; fix every FAIL before building. (The builder
   refuses with a message such as `subtitle too long for one line` or
   `title too long for one line` if one slips through.)
8. **Build** every reel: `python .tools/reel_builder.py <slug>`.
9. **Check:** `check_slug.py <slug>`, a frame sheet, and a listen to the
   first reel's start and end.
10. **Upload and schedule** (needs the one-time setup in `.upload/SETUP.md` and `python3 scripts/install.py --venv`): `python3 .upload/upload_batch.py <slug> 1 2 3 4 5 6 7`. Upload **one reel first** (`youtube_upload.py <reel.mp4> --privacy private`), look at it in Studio, and only then the rest.
11. **Verify live:** run `list_sched.py` and confirm each video id shows as
    private with the right publish time. Never report a schedule from memory.
    Then run `check_processing.py`: a video can upload "successfully" and still
    get stuck in YouTube's processing, with no duration and no thumbnail. It
    looks fine in the list but can never play.
12. **Record and back up:** `sources_add.py <slug>`, commit `docs/records/SOURCES.md`, and add
    anything learned to `CHANGELOG.md`. Do not push to the main branch
    yourself; the owner pushes.

## 6. Smoke test for a new setup

Before a real talk: build **one** 30-second reel from any talk with a
hand-made spec, check the frame sheet (title above the head, subtitle in the
pill at about 80% height, watermark under it, face centred), upload it with
`--privacy private`, confirm it appears in Studio, then delete it **only if
the owner agrees**. Fix whatever looks off before doing a whole talk.

## 7. Things an assistant must never do

* Publish, delete, replace or hide a video the owner did not name.
* Book two reels into one slot, or release many reels at once.
* Guess a speaker's name or a verse. If the video title and the person on
  screen disagree, ask the owner.
* Commit secrets, downloaded talks, finished reels, scripts or fonts.
* Push to the main branch.

The full list of safeguards is in `GUARDRAILS.md`.
