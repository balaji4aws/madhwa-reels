# Reel spec: the data file each reel is built from, and how to fill it in

One spec file per talk: `.work/<slug>/reels.json`. The builder reads it and
turns each entry into a finished reel plus its caption file. Everything a
reader of the channel sees (title, subtitles, description, hashtags, credit)
is written here, so this file is where quality is decided.

## 1. File shape

```json
{
  "slug": "kallapura-sundarakanda-day03",
  "look": "v2",
  "speaker": "Vid. Kallapura Pavamanachar",
  "source_title": "Sundarakanda Day 03 (Kallapura Pavamanachar)",
  "source_url": "https://www.youtube.com/watch?v=VIDEO_ID",
  "note": "Free text for later readers: crop reasoning, trims, doubts, unconfirmed items.",
  "crop_x": 610, "crop_w": 560, "crop_h": 930, "fill": "dark",
  "reels": [ { ...one entry per reel... } ]
}
```

| Key | Meaning |
|---|---|
| `slug` | Short kebab-case name of the talk. Also the folder name under `.sources`, `.work`, `.reels`. |
| `look` | `"v2"` = the current look (one English subtitle line, Kannada only in the description). Older reels used `"v1"`-style looks; do not use them for new work. |
| `speaker`, `source_title`, `source_url` | For credit and for `SOURCES.md`. |
| `note` | Always fill it in: what was decided and why, anything uncertain. |
| `crop_x`, `crop_w`, `crop_h` | The vertical slice cut from the 1920 x 1080 picture (see `BUILD_GUIDE.md`, runbook step 4). `crop_x` is the left edge. `crop_h` is the height of the slice (set it below any watermark burned into the source). Example for a speaker framed left of centre: 560 wide, 930 tall, from x = 610. |
| `fill` | `"dark"` (plain dark background under the picture; use this) or `"mirror_blur"`. |
| `reframe`, `fit_y` | Only for sources that are not 16:9: `"fit"` scales to the full width, centred over a blurred copy. |
| `lower_shift` | Pixels to lift subtitles and watermark together (to clear a banner at the bottom of the source). Default 0. |

### One reel entry

```json
{
  "num": 4,
  "topic": "loans-begin-with-not-enough",
  "start": 2437.37, "end": 2476.37,
  "title_lead": "Loans Begin With", "title_main": "“Not Enough”",
  "subs": [["A Kannada song says: don't take", 0.01, 2.27],
           ["a loan, don't say “not enough”.", 2.27, 4.53]],
  "caption": {
    "title": "Loans Begin With “Not Enough” 🙏 | Madhwa16",
    "description": "English story and teaching … Takeaway: … 🙏 From the … discourse (Day 3) by … Full talk: https://www.youtube.com/watch?v=VIDEO_ID",
    "description_kn": "ಕನ್ನಡ ವಿವರಣೆ … ಸಾರ: … ವಿದ್ವಾನ್ … ಪ್ರವಚನ (ದಿನ 3), ಶ್ರೀ ವ್ಯಾಸರಾಜ ಮಠ (ಸೋಸಲೆ).",
    "hashtags": "#Madhwa16 #Sundarakanda … #Shorts #Contentment",
    "hashtags_kn": "#ಕನ್ನಡ #ಪ್ರವಚನ #ಸುಂದರಕಾಂಡ … #ತೃಪ್ತಿ"
  }
}
```

| Key | Rules |
|---|---|
| `num` | Two-digit number given **once**, never renumbered or reused (the finished file is `<slug>_NN_<topic>.mp4`). |
| `topic` | Kebab-case, 3-8 words, becomes part of the file name. |
| `start`, `end` | Seconds in the **source**, on measured quiet points. Reel length under 60 s; 30-55 s is the target. |
| `title_lead`, `title_main` | The on-screen title in two parts: a white lead and a saffron key phrase. **One line only**: the real limit is the pixel width (about 55 characters, shrinking the type from 38 px to 32 px); `check_spec.py` and the builder fail with `title too long for one line` if it does not fit. |
| `subs` | A list of `[text, start_s, end_s]`, with **times relative to the clip start** (0 = first frame of the reel). The first line should start at about 0.0-0.3 s. |
| `caption` | See section 3. |
| `type` (optional) | One of `Lesson` (advice to apply), `Story` (an episode told), `Analogy` (a comparison or example), `Humour`, `Glory` (praise, doctrine, prayer). `sources_add.py` saves it in `docs/records/reel_tags.tsv`, and the library's type filter uses it. |
| `extra` (optional) | `{"glitch_ok": [[a,b]], "hold_frames": [[a,b]]}` to waive a known harmless flag. |

## 2. Subtitle rules

* **One line, about 38 characters at most** (the real test is that the text
  fits in 930 pixels at Noto Sans Bold 46 px; use the same test in code). Never
  two lines.
* **Each line stays on screen at least 0.9 s.** Lines follow each other with
  no gaps; the last one ends 0.1 s before the reel ends.
* **Meaning, not a word-for-word copy.** Subtitles translate what is said in
  plain English. When the recogniser is noisy, caption only the meaning that
  you are sure of. Never put a guessed word, name or verse on screen.
* **Verses:** show the meaning, never the Sanskrit. If a verse is unclear,
  leave it out.
* The **first line is the hook**: the strongest line, or a question that the
  talk then answers, because feed viewers read the on-screen text before the
  YouTube title.
* Spelling is checked against English plus a list of confirmed spellings for
  Sanskrit and Madhwa names (`sanskrit_terms.py`). Add a name to that list
  only when the owner confirms it.
* A common way to time lines: when the recogniser gives ~10-second segments,
  split each segment's lines across the segment's span in proportion to line
  length, clamp the first segment to the clip start and the last to the clip
  end, then enforce the 0.9 s minimum.

## 3. Caption rules (title, description, hashtags, credit)

**YouTube title:** `<lead> <main>` plus the `title_suffix` from `config.json` (for example ` 🙏 | Your Channel`); the uploader adds ` #Shorts`.
Since 29 Dec 2026 prefer a **quote-led** title where the talk allows: a short
line of what the speaker or a character says, for example `"I Am Never Alone,"
Said Hanuman`. No clickbait, no all caps, no shock emoji, nothing the talk does
not support.

**Description (English):** a few plain sentences that tell the story or the
teaching, then `Takeaway: <one sentence a viewer can act on>`, then 🙏, then
the credit line, then `Full talk: <url>`. Say "a tradition says" for anything
that is not in the source text (for example a story told in the Dasa
tradition, not in Valmiki).

**Description (Kannada)** *(optional: leave `description_kn` and `hashtags_kn` empty if you do not need it)*: the same content in **pure Kannada**, ending with
the takeaway as `ಸಾರ: …` and then the Kannada credit line. **No emoji, no
URLs, no Latin letters** in this text (the orthography check rejects them).

**Credit line (English):** `From the Sundarakanda discourse (Day 3) by Vid.
Kallapura Pavamanachar (Sri Vyasaraja Matha, Sosale).` Use the speaker's name
exactly as the publishing channel gives it. If the title names a speaker but
the person on screen looks different, **ask the owner**; until he confirms,
credit the publishing channel only and use no speaker name or speaker hashtag.

**Hashtags:** your `base_hashtag` from `config.json` first (for example `#YourChannel`), then the series and speaker tags
(`#Sundarakanda #Hanuman #<SpeakerName> #VyasarajaMatha #Pravachana #Ramayana
#Dvaita #Madhva #Devotional`), then `#Shorts`, then one or two topic tags.
Kannada hashtags separately: `#ಕನ್ನಡ #ಪ್ರವಚನ` plus series and topic tags.

## 4. Picking moments (the brief to give an AI model)

The transcript is read **in full** for each talk. The moments are ranked by
what the channel's own numbers show works: its breakout
reels are lessons and comforts a viewer can apply to their own life, with a
strong line in the first 2-3 seconds, 35-57 seconds long. Plot-only recaps of
events get a hundred or so views.

Rank in this order:

1. **Hook:** a line in the first 2-3 seconds that makes a stranger stop (a
   vivid question, a surprising claim, a short quote).
2. **Viewer value:** one clear idea the viewer can use or feel (comfort, advice,
   analogy, humour, a twist).
3. **Completeness:** it ends on the punchline, with no setup the window does
   not carry (or a one-line caption can carry it).
4. **Clean source:** the transcript is clear and nothing needs guessing.

Skip: plot-only narration; stretches that are mostly verse recitation; talk
that attacks other schools, communities or people; harsh remarks about named
people or women; detail of suicide or violence; moments that need a long setup.
Check each pick against `docs/records/SOURCES.md` so no story or punchline repeats a
published reel, and space reels that share a theme.

For each pick, write: start and end seconds on whole transcript segments, a
hook line, a one-paragraph gist, care notes (verses and sung lines to check by
ear, who speaks each line if the recogniser does not say), a quote-led title, a
first caption line (38 characters at most), a one-line takeaway, and a score
for hook strength and viewer value. Give nine ranked picks, a list of "also
strong" and a list of rejected stretches with the reason, then build the best
seven.

## 5. Quality bar before upload

* Every start and end sits on a measured quiet point, confirmed by listening
  to or transcribing the first and last 3 seconds.
* Every subtitle fits on one line and stays 0.9 s or more.
* The Kannada description passes the orthography check.
* The title fits on one line.
* A frame sheet shows the face centred and uncovered, title above the head,
  subtitle readable, watermark visible.
* The credit names the right speaker, and nothing on screen or in the text was
  guessed.
