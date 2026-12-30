# Getting started (technical)

This page is for a person comfortable with a terminal, or for an AI model working for a person. For the plain-language overview, see the [README](../../README.md).

## Quick start

This repository holds everything needed to run the project except three things that must stay yours: **the talks**
(you need the right to clip them: read [`RIGHTS.md`](RIGHTS.md) first), **your YouTube login**, and **the
fonts**, which the installer downloads for you.

**Quick start (about 20 minutes; no YouTube login is needed for the test)**

```bash
git clone https://github.com/balaji4aws/madhwa-reels.git && cd madhwa-reels
python3 -m venv .venv && source .venv/bin/activate     # use ONE Python for every command below
pip install -r requirements/core.txt                          # Pillow, numpy, yt-dlp (also install ffmpeg yourself)
python3 scripts/install.py --fonts                       # copies toolkit/ into the working folders, downloads Noto Sans
python3 scripts/doctor.py                                # says exactly what is missing, and which Python it checked
# edit config.json (see the table below), then:
python3 scripts/make_test_clip.py                        # a synthetic 28-second "talk" and its spec
python3 .assets/make_watermark.py
python3 .tools/reel_builder.py test-talk 01              # builds .reels/test-talk/test-talk_01_smoke-test-reel.mp4
python3 .tools/check_slug.py test-talk                   # the checks; should print OK
python3 .tools/frame_sheet.py look.png .reels/test-talk/test-talk_01_smoke-test-reel.mp4@8   # then LOOK at look.png
```

If you see a title at the top, a subtitle in a dark pill, and your channel address underneath, the toolchain works.
You can then build and check real reels, and (after the one-time setup in `.upload/SETUP.md`) upload them. The
step-by-step for a real talk is in [`BUILD_GUIDE.md`](BUILD_GUIDE.md), section 5.

**`config.json`: the fields to change** (the file is yours and is git-ignored)

| Field | Set it to |
|---|---|
| `channel.name`, `channel.handle`, `channel.url` | Your channel's name, `@handle` and full address (the address is drawn in the watermark). |
| `channel.icon` | A square channel picture (optional; the watermark skips it if the file is missing). |
| `title_suffix` | Appended to every YouTube title, for example ` 🙏 | Your Channel`. |
| `base_hashtag` | The first hashtag on every reel, for example `#YourChannel`. |
| `slots.times`, `slots.utc_offset` | The two daily publishing times and your time zone. |
| `asr.backend` | `none` (dry runs), `indic-conformer` (open Kannada model, see the build guide, section 4.5) or `pipeline` (your own). |

**Known limits.** The transcript step is the hardest part: real talks need either YouTube's captions (weak on verses)
or a large speech model that this project has only tested on its owner's machine. The subtitles are written as
*meaning, not word-for-word*, by a person or a capable AI model that reads the language. The Kannada checks and
descriptions (`description_kn`) are optional: leave `description_kn` and `hashtags_kn` empty if you do not need them.
The test above uses no real talk, so nothing in it needs permission; real talks do (read
[`RIGHTS.md`](RIGHTS.md)).

**What is where**

| Path | What |
|---|---|
| `toolkit/` | The working scripts (builder, checks, cut-point tools, transcript tools, uploader, analytics helpers). `scripts/install.py` copies them into the git-ignored working folders `.tools/`, `.upload/`, `.assets/`, `.work/`. |
| `scripts/` | `install.py`, `doctor.py` (setup check), `backup.py` (zips your specs, upload log and settings; no videos, no logins), `make_test_clip.py` (smoke test), `export_toolkit.py` (maintainer: refresh `toolkit/` from the working folders, with a check that nothing private leaks). |
| `examples/config.example.json` | Your channel's identity, publishing slots and speech recogniser. Copy to `config.json`. |
| `examples/reels.example.json` | A complete one-reel spec you can copy. |
| `docs/` | The guides (`docs/guides/`), the records (`docs/records/`), and the website pages. |
| `requirements/` | The Python packages: `core.txt` (needed), `asr.txt` (speech model, optional), `upload.txt` (YouTube upload). |

**A prompt to give your AI model**

> You are helping me run the reels project in this repository. Read `README.md`, then `docs/guides/RIGHTS.md`, and then
> the other files in `docs/` (the README has a table of them). Then follow the Quick start: run the installer and
> `scripts/doctor.py`, fix what it reports, and run the smoke test until `check_slug.py` prints OK and I have seen a
> frame of the test reel. Do not upload anything. Next, help me fill in `config.json` and, for a real talk I choose,
> follow `docs/guides/BUILD_GUIDE.md` section 5, showing me the frames before you build and asking before you publish,
> delete or replace any video. Never guess a speaker's name or a verse, never commit `config.json`, logins, cookies
> or talks, and never push to my main branch. Ask me whenever the docs and what you see disagree.

**What you must bring yourself:** a YouTube channel, a Google Cloud project with its OAuth client (set up as in
`.upload/SETUP.md`), talks you have permission to clip, and the judgement of the channel owner. The project assumes a
human owner who approves the first reel of every new speaker, camera or look.

