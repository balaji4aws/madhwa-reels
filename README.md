# Madhwa Reels

Turning hour-long Kannada devotional talks into short, faithful vertical videos, for the
[Madhwa16](https://www.youtube.com/@madhwa16/) YouTube channel.

[![Watch the reels: every reel as a card; click one to play it](docs/img/library.jpg)](https://balaji4aws.github.io/madhwa-reels/library.html)

**[Watch the reels](https://balaji4aws.github.io/madhwa-reels/library.html)** (click a reel to play it) or
**[explore the numbers](https://balaji4aws.github.io/madhwa-reels/)** behind them: a tree of talks, a timeline and a table.

## What did I build?

A simple routine that takes a long Kannada devotional talk, finds the moments that make sense on their own, and
turns each one into a short video of under a minute (most are 30 to 55 seconds). Each video gets a title, English subtitles and the channel's
name. Every video is checked, then set to go live on YouTube, two a day.

These short videos are called reels. As of 31 Dec 2026, **162 reels** have been made from **26 talks**: 136 are live
and the rest are scheduled. The live reels have about **2.1 million views**; the best one has 436k. I did it with free
tools and an AI assistant.

## Why I built it?

- The talks carry practical, timeless teaching, but most run an hour or more, and few people watch that on a phone.
- A short video with one clear teaching reaches far more people, and points them back to the full talk and the speaker.
- The aim is to spread the teaching faithfully, not to entertain or win arguments. Accuracy and respect come before
  reach.

## How to use it?

- **Just watch:** open the [reel library](https://balaji4aws.github.io/madhwa-reels/library.html). Click a reel to play it
  in a pop-up with Next and Previous (hover for a quick preview), and search or filter by series or type (lesson, story,
  analogy, humour, glory). Each talk has its own page. Save favourites with ☆, share a reel, or play the
  reel of the day. A switch shows the Kannada descriptions; text size goes from A− to A++, with dark, light and
  high-contrast themes. After one visit the library also opens offline.
- **On your phone:** open the library and choose "Add to Home Screen" to use it like an app.
- **See the numbers:** open the [explorer](https://balaji4aws.github.io/madhwa-reels/). It shows every talk and the
  reels cut from it, as a tree, a timeline or a table, with views and shares.
- **Make your own:** this repository holds the working scripts. Start with
  [`docs/guides/GETTING_STARTED.md`](docs/guides/GETTING_STARTED.md). It is written for someone comfortable with a
  computer, or for an AI assistant working on your behalf, and includes a practice run that needs no real talk and no
  YouTube login (about 20 minutes). Get permission for any talk you use first.

## Key features

1. **Pick a talk** (the channel owner chooses).
2. **Get the words** of the talk, with the time of each line (from YouTube's captions, or by a speech-to-text tool).
3. **Find the moments**: advice, comfort, an analogy, or the high point of a story, each ending on a complete thought.
4. **Make the video**: cut it where the speaker pauses, turn it upright for phones, and add the title, subtitles and
   channel name.
5. **Check, then schedule**: the computer runs checks and a person looks at the result, then YouTube publishes it on
   time.
6. **A record of everything**: every reel and its source talk is listed, and the library and explorer pages are built
   from that list.

The details are in [`docs/guides/WORKFLOW.md`](docs/guides/WORKFLOW.md).

## More to discover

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
| [`docs/guides/FEED.md`](docs/guides/FEED.md) | A data feed (`reels.json`) and an RSS/Atom feed of new reels, for your own website. |
| [`docs/guides/EMBED.md`](docs/guides/EMBED.md) | How to show the reel library on another website. |
| [`docs/records/CHANGELOG.md`](docs/records/CHANGELOG.md) | What changed and what we learned, by date. |

## Caution notes

- **The talks are not mine.** Every talk belongs to its speaker and the institution that published it. I do not
  claim any copyright over them. The reels are short clips shared with the speaker named, a link to the full talk, and
  no change to the meaning. I am re-sharing, not owning.
- **Get permission first** if you use this to clip a talk. Read [`docs/guides/RIGHTS.md`](docs/guides/RIGHTS.md).
- **Be faithful.** Subtitles give the meaning of what was said. Never guess a Sanskrit verse or a name, and always
  credit the speaker.
- **Licence.** Only the scripts, guides and website pages in this repository are mine to license, under the MIT licence
  (see `LICENSE`). It does not cover any talk, speaker or channel.
- **Take-down.** If you are a speaker or publisher and want a reel removed, use the
  [takedown and contact page](https://balaji4aws.github.io/madhwa-reels/contact.html) and it will be taken down
  promptly.
- **Keep secrets out.** Never put YouTube login files or private settings in a public repository.
