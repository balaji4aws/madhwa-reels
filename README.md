# Madhwa Reels

Context for anyone, human or AI model, picking up this project. Read this
first, then the docs it points to.

## Purpose

This project turns long Kannada devotional talks (pravachanas) from the
Madhwa (Dvaita) tradition into short vertical videos, called reels, for the
**Madhwa16** YouTube channel: [youtube.com/@madhwa16](https://www.youtube.com/@madhwa16/).

## See every reel

**[Open the reel library](https://balaji4aws.github.io/madhwa-reels/library.html)**: every reel in one collection, best first.
**Hover a reel to play it** (tap on a phone), click to open it on YouTube, and search, sort or filter by series.
Reels not yet public wait in a "Coming soon" row at the end.

[![The reel library: every reel as a card with its real frame; hover to play](docs/img/library.jpg)](https://balaji4aws.github.io/madhwa-reels/library.html)

**[Open the interactive explorer](https://balaji4aws.github.io/madhwa-reels/)**: the same reels as a tree, a timeline and a
sortable table, with views, retention and filters.

[![The explorer: talks and their reels as a tree, with a detail panel](docs/img/explorer-tree.png)](https://balaji4aws.github.io/madhwa-reels/)

[![The explorer: every reel on a timeline, higher means more views](docs/img/explorer-timeline.png)](https://balaji4aws.github.io/madhwa-reels/#v=scatter)

(GitHub cannot run a player or scripts inside this page, so these are pictures; click any of them to open the real
thing.)

And the overview, drawn by GitHub itself (series, talks, and how many reels came from each):

<!-- graph:start -->
```mermaid
flowchart LR
  CH(["Madhwa16: 162 reels from 26 talks"])
  CH --> S0["Venkatachala series<br/>7 talks, 43 reels"]
  S0 --> T0_0["Venkatachala · Episode 1<br/>5 reels"]
  S0 --> T0_1["Venkatachala · Episode 2<br/>5 reels"]
  S0 --> T0_2["Venkatachala · Episode 3<br/>5 reels"]
  S0 --> T0_3["Venkatachala · Episode 4<br/>7 reels"]
  S0 --> T0_4["Venkatachala · Episode 5<br/>5 reels"]
  S0 --> T0_5["Venkatachala · Episode 6<br/>9 reels"]
  S0 --> T0_6["Venkatachala · Episode 7<br/>7 reels"]
  CH --> S1["Madhwacharya Avatara<br/>1 talks, 5 reels"]
  S1 --> T1_0["Madhwacharya avatara<br/>5 reels"]
  CH --> S2["Satyaparayana Mahime<br/>1 talks, 5 reels"]
  S2 --> T2_0["Satyaparayana mahime<br/>5 reels"]
  CH --> S3["Madhwa Mata · Prabhanjanacharya<br/>1 talks, 6 reels"]
  S3 --> T3_0["Madhwa mata prabhanjanacharya<br/>6 reels"]
  CH --> S4["Sandhyavandane &amp; Tulasi · Prabhanjanacharya<br/>1 talks, 6 reels"]
  S4 --> T4_0["Sandhyavandane tulasi prabhanjanacharya<br/>6 reels"]
  CH --> S5["Madhwajayanti · Sarkara<br/>1 talks, 3 reels"]
  S5 --> T5_0["Madhwajayanti sarkara<br/>3 reels"]
  CH --> S6["Karthika Snana &amp; Arghya<br/>1 talks, 3 reels"]
  S6 --> T6_0["Karthika snana arghya<br/>3 reels"]
  CH --> S7["Divine Effects of Daily Rituals<br/>1 talks, 7 reels"]
  S7 --> T7_0["Divine effects daily rituals<br/>7 reels"]
  CH --> S8["Sundarakanda · Vid. Sathyamurthy Achar<br/>7 talks, 49 reels"]
  S8 --> T8_0["Sathyamurthy · Day 1<br/>7 reels"]
  S8 --> T8_1["Sathyamurthy · Day 2<br/>7 reels"]
  S8 --> T8_2["Sathyamurthy · Day 3<br/>7 reels"]
  S8 --> T8_3["Sathyamurthy · Day 4<br/>7 reels"]
  S8 --> T8_4["Sathyamurthy · Day 5<br/>7 reels"]
  S8 --> T8_5["Sathyamurthy · Day 6<br/>7 reels"]
  S8 --> T8_6["Sathyamurthy · Day 7<br/>7 reels"]
  CH --> S9["Sundarakanda 2016 · Vid. Kallapura Pavamanachar<br/>5 talks, 35 reels"]
  S9 --> T9_0["Kallapura · Day 1<br/>7 reels"]
  S9 --> T9_1["Kallapura · Day 2<br/>7 reels"]
  S9 --> T9_2["Kallapura · Day 3<br/>7 reels"]
  S9 --> T9_3["Kallapura · Day 4<br/>7 reels"]
  S9 --> T9_4["Kallapura · Day 5<br/>7 reels"]
```
<!-- graph:end -->

## Why it exists

- The talks carry practical, timeless teaching, but most run an hour or more.
  Very few people watch that on a phone.
- A reel of 30 to 55 seconds, holding one clear teaching, reaches far more
  people and points them back to the full talk and the speaker.
- The goal is to spread these teachings faithfully, not to entertain or to
  win arguments. Accuracy and respect come before reach.

## What the project does

- Takes a talk the channel owner chooses.
- Finds moments that stand on their own: a lesson the viewer can apply, a
  comfort, an analogy, or the high point of a story.
- Turns each moment into a reel with a title, English subtitles and the
  channel watermark, all in one consistent look.
- Checks every reel before it goes out, then schedules it on YouTube, two a
  day.
- Keeps a record of every reel and its source talk, and tracks how the
  channel is doing.

As of 29 Dec 2026 the channel has **162 reels made from 26 talks**
(`docs/SOURCES.md`).

## Start here (for a person, or an AI model working for a person)

This repository holds everything needed to run the project except three things that must stay yours: **the talks**
(you need the right to clip them: read [`docs/RIGHTS.md`](docs/RIGHTS.md) first), **your YouTube login**, and **the
fonts**, which the installer downloads for you.

**Quick start (about 20 minutes; no YouTube login is needed for the test)**

```bash
git clone https://github.com/balaji4aws/madhwa-reels.git && cd madhwa-reels
python3 -m venv .venv && source .venv/bin/activate     # use ONE Python for every command below
pip install -r requirements.txt                          # Pillow, numpy, yt-dlp (also install ffmpeg yourself)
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
step-by-step for a real talk is in [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md), section 5.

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
[`docs/RIGHTS.md`](docs/RIGHTS.md)).

**What is where**

| Path | What |
|---|---|
| `toolkit/` | The working scripts (builder, checks, cut-point tools, transcript tools, uploader, analytics helpers). `scripts/install.py` copies them into the git-ignored working folders `.tools/`, `.upload/`, `.assets/`, `.work/`. |
| `scripts/` | `install.py`, `doctor.py` (setup check), `make_test_clip.py` (smoke test), `export_toolkit.py` (maintainer: refresh `toolkit/` from the working folders, with a check that nothing private leaks). |
| `config.example.json` | Your channel's identity, publishing slots and speech recogniser. Copy to `config.json`. |
| `examples/reels.example.json` | A complete one-reel spec you can copy. |
| `docs/` | The rules, the guides and the history (below). |

**Reading order for an AI model**

1. This file, then [`docs/RIGHTS.md`](docs/RIGHTS.md).
2. [`docs/STYLE.md`](docs/STYLE.md) (how a reel looks) and [`docs/GUARDRAILS.md`](docs/GUARDRAILS.md) (what is never done without asking).
3. [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md) (setup, what each script does, the runbook) and [`docs/REEL_SPEC.md`](docs/REEL_SPEC.md) (the spec file, caption rules, how to pick moments).
4. [`docs/WORKFLOW.md`](docs/WORKFLOW.md), [`docs/NOTES.md`](docs/NOTES.md), [`docs/CHANGELOG.md`](docs/CHANGELOG.md), [`docs/GROWTH_PLAN.md`](docs/GROWTH_PLAN.md).

**A prompt to give your AI model**

> You are helping me run the reels project in this repository. Read `README.md`, `docs/RIGHTS.md` and everything
> else under `docs/` in the order the README gives. Then follow the Quick start: run the installer and
> `scripts/doctor.py`, fix what it reports, and run the smoke test until `check_slug.py` prints OK and I have seen a
> frame of the test reel. Do not upload anything. Next, help me fill in `config.json` and, for a real talk I choose,
> follow `docs/BUILD_GUIDE.md` section 5, showing me the frames before you build and asking before you publish,
> delete or replace any video. Never guess a speaker's name or a verse, never commit `config.json`, logins, cookies
> or talks, and never push to my main branch. Ask me whenever the docs and what you see disagree.

**What you must bring yourself:** a YouTube channel, a Google Cloud project with its OAuth client (set up as in
`.upload/SETUP.md`), talks you have permission to clip, and the judgement of the channel owner. The project assumes a
human owner who approves the first reel of every new speaker, camera or look.

## Principles to respect when working on it

1. **Faithful to the speaker.** Subtitles give the meaning of what was said.
   Nothing is invented, and Sanskrit verses or names are never guessed.
2. **Credit always.** Every reel names the speaker with full respect and
   links to the original talk. A speaker's name is never guessed; ask.
3. **Nothing divisive.** Skip passages that attack other traditions,
   communities or people. Prefer positive teaching.
4. **The live channel is protected.** Deleting, replacing or hiding a
   published video happens only when the owner names that video.
5. **The owner decides the rules.** A one-off request is not a new standing
   rule.
6. **Measure, then change.** The channel's own analytics decide which kinds of
   reel to make more of. Changes are made as tests with a review date and a
   written pass mark (`docs/GROWTH_PLAN.md`), not by feel.
7. **Use the rules of the platform.** YouTube's monetization policies on
   reused content apply to this channel. Read `docs/GROWTH_PLAN.md` before
   promising anyone that the channel will earn.

## Where to read next

| Doc | Read it for |
|---|---|
| [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md) | Requirements, folder layout, YouTube setup, what each script does (with exact settings), the runbook and the smoke test. |
| [`docs/RIGHTS.md`](docs/RIGHTS.md) | Permission, credit, YouTube's copyright and reused-content rules, and the licence. Read before publishing. |
| [`docs/REEL_SPEC.md`](docs/REEL_SPEC.md) | The per-talk spec file, subtitle and caption rules, credit rules, and how to pick and rank moments. |
| [`docs/WORKFLOW.md`](docs/WORKFLOW.md) | How a talk becomes live reels, step by step, at a high level. |
| [`docs/STYLE.md`](docs/STYLE.md) | Every style rule: framing, text, colours, timing, descriptions, credit. |
| [`docs/GUARDRAILS.md`](docs/GUARDRAILS.md) | The checks and safeguards in place, and what is never done without asking. |
| [`docs/NOTES.md`](docs/NOTES.md) | The speech-to-text models tried so far and what was learned. |
| [`docs/GROWTH_PLAN.md`](docs/GROWTH_PLAN.md) | The channel's numbers, the growth and monetization plan, what is being tested, and how the one-month review is judged. |
| [`docs/SOURCES.md`](docs/SOURCES.md) | Every reel made, its source talk and its YouTube link, with an overview graph. The [interactive explorer](https://balaji4aws.github.io/madhwa-reels/) (GitHub Pages) lets you open each talk and see the reels cut from it, as a tree, a timeline or a table, with views and filters. |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Dated history of decisions and lessons. |

## What is not in this repository

The downloaded talks, finished videos, fonts, your `config.json` and your YouTube login stay on your own computer
(they are git-ignored). Never add `client_secret.json`, `token.json`, browser cookies or the upload ledger to a
repository, even by accident. The code and documents are under the MIT licence (`LICENSE`); the licence does not
cover any talk, speaker or channel (`docs/RIGHTS.md`).
