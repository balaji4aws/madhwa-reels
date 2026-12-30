# Guardrails: the checks and safeguards in place

These protect the quality of every reel and the safety of the live channel.
Each one exists because of something that really happened or nearly did.

## 1. Checks while a reel is built

The builder **refuses** to make a reel if any of these fail:

| Check | Why |
|---|---|
| The reel is 60 seconds or longer. | The channel's hard rule is under 60 seconds. |
| A subtitle line is too long for one line. | Two-line subtitles cover the speaker and read badly on phones. |
| A title is too long for one line. | Same reason, at the top of the frame. |
| The cut crosses a glitch in the source video. | One talk had a 1.6-second "Missing File" card that reached a reel. |
| The Kannada description has broken letters. | Wrong vowel signs, or a letter from another script, slip in when typing. |

## 2. Checks before a reel is released

| Check | How |
|---|---|
| Size and length | Vertical 1080 x 1920, under 60 seconds. |
| Spelling | English against a dictionary; Sanskrit and Madhwa names against a list of confirmed spellings. Unknown names are flagged, never guessed. |
| Clean ending | The quiet after the last word is measured on the finished reel, so it never ends mid-word. |
| Every frame | The finished reel is scanned frame by frame for glitches. A single sample frame once missed one. |
| A look | A few frames are viewed: title, subtitles and watermark readable, nothing overlapping, the speaker's face clear. |
| A listen | The start and end are heard. Passing numbers alone have been wrong before. |
| Content | The moment ends on a complete thought and attacks no one. |

## 3. Safeguards on the live channel

- **Deleting, replacing or hiding** a published video happens only when the
  owner names that video. Its id and title are stated first.
- **Deleting is permanent**, and replacing is not a swap: the new video gets
  a new link and the old views are lost. This is said every time.
- **One reel per slot.** Two reels are never booked into the same slot, and
  nothing is published at once unless the owner asks. Releasing many reels on
  the same day cost them most of their views.
- **A record of booked slots** is kept, because YouTube doesn't always show a
  reel that was scheduled minutes ago. Without it, two reels once landed on
  the same day. Deleting a scheduled reel frees its slot in the record.
- **Uploaded does not mean playable.** After every upload, confirm YouTube finished processing the video (it has a
  length and a thumbnail). One reel sat for a month stuck in processing: it showed as public but could never play,
  and had no thumbnail.
- **Status is read, not remembered.** What is scheduled, public or stuck is read live from YouTube before it is
  reported. Never say something is scheduled, pushed or published from memory.
- **Volume and the first line are checked before upload.** `loudness_check.py` flags a reel noticeably quieter than the rest (the
  channel's reels run from about -20 to -9 LUFS, median -13; YouTube turns loud ones down but never turns quiet ones up).
  `check_spec.py` warns about a filler or lead-in first line, a stub, an over-long first line, or one that only repeats the
  title. These are advice: the channel's own numbers do not show that questions, quotes or short first lines win.
- **A vanished reel never leaves a broken card.** `reel_health.py` runs every day: a reel that is deleted, private or stuck is dropped
  from the pages, the feed and the share links at the next rebuild, and a reel with embedding switched off opens on YouTube
  instead of failing in the player. The owner is warned.
- **A repeated moment is caught before building.** `dup_moments.py` compares each new reel with every earlier one (same
  time range of the same video, or the same wording). A repeated talk must give new moments.
- **A new look or name is flagged.** `speaker_check.py` warns when a talk looks unlike its series or the title names no
  credited speaker. It only warns: a person confirms the speaker from the frames, and a name is never guessed.
- **A review reel first** for a new speaker or a new look. The rest are made
  only after the owner approves it.
- **No large batch of uploads** unless the owner asked for those reels.
- **Instagram is never automated.**

## 4. Safeguards on credit and content

- The speaker is credited in every reel. If the video doesn't name the
  speaker, the owner is asked.
- Verses are shown by their meaning. A word of a verse is never guessed.
- Passages criticising other traditions, communities or people are skipped.

## 5. Safeguards on files and logins

- The YouTube login files are never shown, shared or published. If one is
  ever exposed, it is reset.
- **The local records are backed up.** The specs, upload log, schedule record, captions and settings live only on the
  owner's computer. `scripts/backup.py` zips them (about 3 MB, no videos, never a login file) into a folder outside the
  project, and runs by itself after every upload batch and every `sources_add.py`. The zips should be copied off the
  computer too (a cloud-synced folder or an external drive).
- Files are never deleted in bulk with wildcards, and the full list is shown
  before anything is deleted. Downloaded talks and finished reels are kept.
- If something looks missing, it is checked before assuming it's lost. Once,
  "missing" files had simply been removed by the owner.
- Talks, finished videos, fonts, `config.json` and logins stay on the owner's
  computer, never in this repository. The scripts are published in `toolkit/`
  and are checked for private paths and secrets before every export
  (`scripts/export_toolkit.py`).

## 6. Safeguards on the rules themselves

- A style rule changes only with the owner's agreement.
- A one-off instruction does not become a standing rule without asking.
- A reel outside the current task is not rebuilt or re-uploaded; it is
  suggested instead.
