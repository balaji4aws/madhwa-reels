# Madhwa Reels

Turning hour-long Kannada devotional talks into short, faithful vertical videos, for the
[Madhwa16](https://www.youtube.com/@madhwa16/) YouTube channel.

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

## See every reel

A **Library | Explorer** toggle sits at the top left of the site.

**[Library](https://balaji4aws.github.io/madhwa-reels/library.html)**: watch every public reel, best first. Hover a
reel to play it (tap on a phone), click to open it on YouTube, and search, sort or filter by series.

[![The reel library: every reel as a card with its real frame; hover to play](docs/img/library.jpg)](https://balaji4aws.github.io/madhwa-reels/library.html)

**[Explorer](https://balaji4aws.github.io/madhwa-reels/)**: the same reels with their numbers (views, shares,
new subscribers). A **Tree | Timeline | Table** switch after the search box changes the view: Tree shows each
talk and the reels cut from it, Timeline shows each reel by date and views, and Table lets you sort and compare.

[![The explorer: talks and their reels as a tree, with a detail panel](docs/img/explorer-tree.png)](https://balaji4aws.github.io/madhwa-reels/)

(GitHub cannot run a player or scripts inside this page, so these are pictures; click them to open the real thing.)

## Rules we keep

1. **Faithful to the speaker.** Subtitles give the meaning of what was said. Nothing is made up, and a Sanskrit verse
   or a name is never guessed.
2. **Credit always.** Every reel names the speaker with respect and links to the original talk.
3. **Nothing divisive.** Passages that attack other traditions, communities or people are skipped.
4. **The live channel is protected.** A published video is deleted or replaced only when the owner names that video.
5. **The owner decides the rules.** A one-off request is not a new standing rule.
6. **Learn from the numbers.** The channel's own results decide which kinds of reel to make more of.
7. **Respect the platform.** Follow YouTube's copyright rules ([`docs/guides/RIGHTS.md`](docs/guides/RIGHTS.md)).

## Want to try it yourself?

You can. The repository holds the working scripts, the rules and a small practice run that needs no real talk and no
YouTube login. It takes about 20 minutes.

- **Start here:** [`docs/guides/GETTING_STARTED.md`](docs/guides/GETTING_STARTED.md). It is written for someone comfortable with a
  computer, or for an AI assistant working on your behalf, and it includes a ready-made instruction you can give one.
- **Read this first:** [`docs/guides/RIGHTS.md`](docs/guides/RIGHTS.md). You need permission from the speaker or the publisher before
  you cut up a talk.

You will need to bring your own YouTube channel, talks you have permission to use, and your own judgement. The tools do
the cutting and checking; a person decides what goes out.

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

## What is not in this repository

The talks, the finished videos, your settings and your YouTube login stay on your own computer. Never put your login
files in a public repository. The code and documents are under the MIT licence (`LICENSE`). That licence does not cover
any talk, speaker or channel.
