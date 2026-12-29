# Madhwa Reels

Context for anyone, human or AI model, picking up this project. Read this
first, then the docs it points to.

## Purpose

This project turns long Kannada devotional talks (pravachanas) from the
Madhwa (Dvaita) tradition into short vertical videos, called reels, for the
**Madhwa16** YouTube channel: [youtube.com/@madhwa16](https://www.youtube.com/@madhwa16/).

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

## Start here (for a person or an AI model that wants to run this)

This repository holds the **complete written description** of the project: how
a reel looks, how a talk becomes reels, every rule and safeguard, the exact
numbers and commands, and the history of what was learned. It does **not**
hold the scripts, the downloaded talks, the finished videos, the fonts or the
YouTube login. Those stay on the owner's computer (some are private, some are
large, and the fonts and talks are not ours to publish). Everything else needed
to rebuild the working setup is written down.

**Reading order**

1. This file.
2. [`docs/STYLE.md`](docs/STYLE.md): how a reel looks and reads.
3. [`docs/GUARDRAILS.md`](docs/GUARDRAILS.md): what is checked and what is never done without asking.
4. [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md): what to install, the scripts to write (with exact settings), the YouTube setup, and a 12-step runbook for one talk.
5. [`docs/REEL_SPEC.md`](docs/REEL_SPEC.md): the data file each reel is built from, the subtitle and caption rules, and the brief for picking moments.
6. [`docs/WORKFLOW.md`](docs/WORKFLOW.md), [`docs/NOTES.md`](docs/NOTES.md), [`docs/CHANGELOG.md`](docs/CHANGELOG.md): the pipeline at a glance, the speech-to-text notes, and why each rule exists.
7. [`docs/GROWTH_PLAN.md`](docs/GROWTH_PLAN.md): the channel's numbers, what is being tested, and the route to earning money on YouTube.

**A prompt to give your AI model**

> You are helping me run the Madhwa Reels project from this repository. First
> read `README.md` and everything under `docs/` in the order the README gives.
> Then (1) check my computer against `docs/BUILD_GUIDE.md` section 1 and tell
> me what is missing; (2) write the scripts described in section 4 of that
> guide into `.tools/`, `.assets/`, `.upload/` and `.work/`, matching the
> settings exactly, and run the smoke test in section 6 on one talk I choose,
> showing me the frames before you go on; (3) never publish, delete or replace
> a video I have not named, never guess a speaker's name or a verse, never
> commit secrets, and never push to the main branch. Ask me whenever the
> docs and what you see disagree.

**What you must bring yourself:** a YouTube channel, a Google Cloud project
with its OAuth client (set up as in the build guide), the talks you have the
right to clip, and the judgement of the person who owns the channel. The
project is built around a human owner who approves the first reel of every new
speaker, camera or look.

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
| [`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md) | Everything needed to rebuild the toolchain and publish a first reel: requirements, folder layout, YouTube setup, each script's exact behaviour, the runbook and the smoke test. |
| [`docs/REEL_SPEC.md`](docs/REEL_SPEC.md) | The per-talk spec file, subtitle and caption rules, credit rules, and how to pick and rank moments. |
| [`docs/WORKFLOW.md`](docs/WORKFLOW.md) | How a talk becomes live reels, step by step, at a high level. |
| [`docs/STYLE.md`](docs/STYLE.md) | Every style rule: framing, text, colours, timing, descriptions, credit. |
| [`docs/GUARDRAILS.md`](docs/GUARDRAILS.md) | The checks and safeguards in place, and what is never done without asking. |
| [`docs/NOTES.md`](docs/NOTES.md) | The speech-to-text models tried so far and what was learned. |
| [`docs/GROWTH_PLAN.md`](docs/GROWTH_PLAN.md) | The channel's numbers, the growth and monetization plan, what is being tested, and how the one-month review is judged. |
| [`docs/SOURCES.md`](docs/SOURCES.md) | Every reel made, its source talk and its YouTube link, with an overview graph. The [interactive explorer](https://balaji4aws.github.io/madhwa-reels/) (GitHub Pages) lets you open each talk and see the reels cut from it, as a tree, a timeline or a table, with views and filters. |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Dated history of decisions and lessons. |

## What is not in this repository

The videos, downloaded talks, scripts, fonts and upload login stay on the
owner's computer. This repository holds the description of the project, in
enough detail to rebuild them. Never add the YouTube login files
(`client_secret.json`, `token.json`), browser cookies or the upload ledger to
this repository, even by accident.
