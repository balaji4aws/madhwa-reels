# Madhwa Reels

Turning hour-long Kannada devotional talks into short, faithful vertical videos, for the
[Madhwa16](https://www.youtube.com/@madhwa16/) YouTube channel.

[![Watch the reels: every reel as a card; hover to play](docs/img/library.jpg)](https://balaji4aws.github.io/madhwa-reels/library.html)

**[Watch the reels](https://balaji4aws.github.io/madhwa-reels/library.html)** (hover a reel to play it) or
**[explore the numbers](https://balaji4aws.github.io/madhwa-reels/)** behind them: a tree of talks, a timeline and a table.

## What we built

A simple routine: take a long talk, find the moments that make sense on their own, and turn each one into a short
video of 30 to 55 seconds. Each video gets a title, English subtitles and the channel's name. Every video is checked,
then set to go live on YouTube, two a day.

These short videos are called reels. As of 29 Dec 2026 the channel has **162 reels from 26 talks** and about **2.0 million views**; the best reel has 432k.
One person, free tools and an AI assistant did all of it. This page shows what was made and how, and the rest of the
repository lets you (or an AI assistant working for you) do the same with talks you have permission to use.

## Why

- The talks carry practical, timeless teaching, but most run an hour or more, and few people watch that on a phone.
- A short video with one clear teaching reaches far more people, and points them back to the full talk and the speaker.
- The aim is to spread the teaching faithfully, not to entertain or win arguments. Accuracy and respect come before reach.

## How it works

1. **Pick a talk** (the channel owner chooses).
2. **Get the words** of the talk, with the time of each line (from YouTube's captions, or by a speech-to-text tool).
3. **Find the moments**: advice, comfort, an analogy, or the high point of a story, each ending on a complete thought.
4. **Make the video**: cut it where the speaker pauses, turn it upright for phones, and add the title, subtitles and channel name.
5. **Check, then schedule**: the computer runs checks and a person looks at the result, then YouTube publishes it on time.

The details are in [`docs/guides/WORKFLOW.md`](docs/guides/WORKFLOW.md).

## More to read

| Page | What it covers |
|---|---|
| [`docs/guides/RIGHTS.md`](docs/guides/RIGHTS.md) | Permission, credit, and YouTube's rules. Read before publishing. |
| [`docs/guides/GETTING_STARTED.md`](docs/guides/GETTING_STARTED.md) | Set it up and run the practice reel. |
| [`docs/guides/WORKFLOW.md`](docs/guides/WORKFLOW.md) | How a talk becomes live reels, step by step. |
| [`docs/guides/STYLE.md`](docs/guides/STYLE.md) | How a reel should look and read. |
| [`docs/guides/GUARDRAILS.md`](docs/guides/GUARDRAILS.md) | The checks and safeguards we use. |
| [`docs/guides/BUILD_GUIDE.md`](docs/guides/BUILD_GUIDE.md) | The detailed technical guide to every script. |
| [`docs/guides/REEL_SPEC.md`](docs/guides/REEL_SPEC.md) | The file that describes each reel, and how moments are chosen. |
| [`docs/guides/NOTES.md`](docs/guides/NOTES.md) | The speech-to-text tools we tried and what we learned. |
| [`docs/records/SOURCES.md`](docs/records/SOURCES.md) | Every reel made, and the talk it came from. |
| [`docs/guides/EMBED.md`](docs/guides/EMBED.md) | How to show the reel library on another website. |
| [`docs/records/CHANGELOG.md`](docs/records/CHANGELOG.md) | What changed and what we learned, by date. |

## Licence and rights

- **The talks are not ours.** Every talk belongs to its speaker and the institution that published it. We do not claim
  any copyright over them. The reels are short clips shared with the speaker named, a link to the full talk, and no
  change to the meaning. We are re-sharing, not owning.
- **What this repository owns.** Only the scripts, the guides and the website pages here, which are under the MIT
  licence (see `LICENSE`). That licence does not cover any talk, speaker or channel.
- **If you are a speaker or publisher** and want a reel removed, contact the channel owner and it will be taken down
  promptly. More in [`docs/guides/RIGHTS.md`](docs/guides/RIGHTS.md).
- Never put YouTube login files or private settings in a public repository.
