# Changelog

What changed and what was learned, newest first. Each rule in `STYLE.md` and
`GUARDRAILS.md` traces back to one of these.

## December 2026

- **Ready for the website** (30 Dec). The library now loads small copies of the pictures (about 11 KB each instead of about
  75 KB; the whole page is about 340 KB, not 10 MB). A Lighthouse audit of the live pages gave 99 for speed, 100 for
  accessibility, best practices and search; its findings (a red button too faint for white text, small footer links,
  small text, a missing favicon) were fixed. A daily check drops deleted or private reels from the pages. There are
  About, Speakers and credits, Takedown and contact, and Privacy pages, and a "Report a problem" link in the player.
- **Volume and hooks** (30 Dec). Measured all 162 reels: median -13 LUFS, from -19.9 to -9.4 (spread 1.5). Seven were
  quieter than -15.5 and the Kallapura talks sit about 2 LU below the Sathyamurthy talks. A check now flags quiet reels
  and can fix the audio of one that is not uploaded yet. The first-line check only flags objective weak spots: in the
  channel's own data (95 reels) openers with a question or a quote did not do better, and the sample is too small to
  say more.
- **Playlists** (30 Dec). One public playlist per talk and one per series that has several talks, reels in order, with a
  link to them in each reel's description, so a viewer can keep going. Done over several days because of YouTube's daily
  quota and its limit on creating playlists; the daily job keeps them up to date.
- **The pages grew up** (30 Dec). The library has a Kannada/English switch, larger text and a high-contrast theme (about
  46% of the audience is 55 or older), a pop-up player with next and previous, filters by type (Lesson, Story, Analogy,
  Humour, Glory), and one page per talk. The explorer shows a collapsible list on phones. Both pages install as an app.
  A daily job refreshes them and warns when fewer than 3 days of reels are scheduled. A GitHub check builds the practice
  reel on every push. `new_talk.py` and `finish_talk.py` run the two halves of a talk, with a repeated-moment check and
  a speaker check in between.
- **A backup for the local records** (30 Dec). The specs, upload log, schedule record, captions and settings were only on
  one computer. `scripts/backup.py` now zips them (about 3 MB, never any login file, never videos) after every upload
  batch, keeps the last 14, and can verify and restore them.
- **An upload can stall silently** (30 Dec). One reel looked public for a month but was stuck in processing, so it had
  no thumbnail and could not play. The rule now: after uploading, check that processing finished
  (`check_processing.py`), and read the schedule back live. A re-upload fixed it; the other 258 videos were fine.
- **The library needs embeddable videos.** Ten early reels had embedding switched off, so the hover preview could not
  play them. `embed_fix.py` turned it on. New uploads should be checked with `embeddable_check.py`.
- **The title test.** Quote-led titles (Day 3) are compared with plain statements (Day 2) as a controlled test, and the
  new slots (1 PM and 7 PM) are compared with the old ones, each judged after a month against a written pass mark.
- **Two long Sundarakanda series.** Vid. Sathyamurthy Achar Days 1-7 (49
  reels) and the 2016 series Days 1-5 (35 reels). Each talk gives seven reels,
  two a day.
- **A transcript is sometimes not usable.** For some talks YouTube's captions
  were missing, and for others the English was a bad machine translation. The
  local Kannada speech model was used instead, and its output is read with
  care (names and verses are often garbled).
- **The queue ran dry once** (3-9 Dec): twelve slots passed with no reel. Rule:
  check the end of the queue before a talk is finished.
- **Channel analytics, 29 Dec.** Six of 94 reels hold 86% of all views; the
  median reel has 170 views. The breakouts came 97% from the Shorts feed, all
  from non-subscribers. Viewing behaviour (retention, swipe-away) is nearly
  the same on winners and flops, so the gap is how many people YouTube shows a
  reel to, not how well it holds them. The audience is 99% India and about
  46% aged 55+. Quote-style titles had the best breakout rate (5 of 15 reached
  10k views); "Don't..." and "Why..." titles had none. These are small
  samples.
- **Changes started:** hook-first moment picking, quote-led titles, first subtitle line as the hook, a Takeaway line, and new publishing slots at 1 PM and 7 PM IST from 6 Jan 2027. Each is judged against a written pass mark after a month.
- **The repository can now be cloned and run.** The working scripts are published
  in `toolkit/` (checked for private paths and secrets on every export), with an
  installer, a setup check (`scripts/doctor.py`), a synthetic test clip and example
  spec for a smoke test, one settings file for the channel's identity and slots
  (`examples/config.example.json`), a choice of speech recogniser, `requirements/`, an
  MIT licence for the code and `docs/guides/RIGHTS.md` (permission, credit, YouTube's
  rules). Tested from a fresh clone: install, doctor, test clip, build and checks
  pass. A cold-start trial by a fresh AI model followed.
- **The docs now stand alone.** `BUILD_GUIDE.md` and `REEL_SPEC.md` were
  added, and the README rewritten, so someone else (or their AI model) can
  rebuild the scripts and run the workflow from this repository alone. The
  scripts, talks, videos, fonts and logins stay local.
- **A speaker mismatch was caught, then resolved.** Day 5 of the 2016 series
  is titled for Vid. Kallapura Pavamanachar, but the man on screen looked
  different from Days 1-4. The reels were first credited to the publishing
  channel only; the owner then confirmed the speaker, and the credit and
  hashtag were updated on all seven reels.

## November 2026

- **One reel per slot beats batches.** The first week of YouTube data showed
  reels released one per slot had a median of about 10,800 views, against
  about 50 for reels released four or more on the same day. The channel's
  Shorts views jumped from a few dozen a day to 17,000–60,000 a day from
  28 Oct, all from YouTube's Shorts feed, none from ads.
- **The opening seconds matter most.** About two-thirds of viewers swipe away
  in the first second or two. New rule: open on the strongest line, with the
  title on screen from the first frame.
- **Length is not the deciding factor.** The biggest reels ran 32–50 seconds.
  "Shortest first" stays the order to try, but never at the cost of the
  ending.
- **Long full talks hold almost nobody.** On long uploads, viewers watched
  about 1% of the video. Short 3–6 minute pieces do far better.
- The YouTube login now recovers by itself when it expires.

## Late October 2026

- **Readable watermark.** The white web address vanished against white robes.
  It now sits on a dark rounded band, like the subtitles. The three Karthika
  reels were re-uploaded with it, which gave them new links.
- **New talk: Karthika Masa Mahatmya** by Purandara Aacharya (Sri Uttaradhi
  Matha Adhyatmavani). Three reels. The video was already vertical, so it
  sits full width over a blurred copy. The owner asked for these to go live
  straight away instead of being scheduled.
- **Kannada typing slips** (wrong vowel signs, a stray letter from another
  script) were caught by the automatic Kannada check before upload.
- **Two reels a day, at 6 AM and 6 PM India time**, up from one a day.
- **25 reels from five talks**, scheduled through 11 Nov. One short news
  clip (Madhva Jayanti made an official day) could only give three reels, so
  the other two came from a longer talk.
- **Speaker credit on every reel**, including Sri Satyatmateertha
  Shripadangalavaru for the Satyaparayana talk.
- **Better speech-to-text was tested** and not adopted for the normal flow.
  It only helps with verses. See `NOTES.md`.

## 23 October 2026: the big day of rules

Most of the current rules were set in one long day of making reels and
getting the owner's feedback.

- **Abrupt endings, solved in three steps.** First, more quiet after the last
  word: not enough. Then a soft fade at each end: better, but some reels still
  felt cut off. The real fix: choose moments whose *thought* is finished,
  meaning advice or the high point of a story, not the middle of an
  explanation.
- **Under 60 seconds became a hard rule.** Short moments are tried first.
- **No review before upload.** A reel that passes every check goes straight
  to YouTube; the owner reviews on the channel. Finished reels are kept, not
  deleted.
- **Every frame is scanned.** One source had a 1.6-second "Missing File" card
  that a single preview frame missed, and it reached a reel.
- **Scheduled publishing.** Reels are uploaded ahead of time and YouTube
  releases them at the set hour.
- **Subtitles: English only.** A Kannada-plus-English version was tried; the
  English had been shrunk to fit and looked blurry on phones. English went
  back to full size, and Kannada moved into the descriptions and hashtags.
- **One font for everything** (Noto Sans), a one-line title, and the full
  channel address in the watermark.
- **Repeated talks are fine.** When a talk comes back, new reels must be new
  moments.
- One early test video with a wrong title was deleted from the channel at the
  owner's request, after its id and title were confirmed.

## 22 October 2026: the start

- **First reels** from the Venkatachala series of talks.
- **A cut-placement tool** was built: it moves a rough cut to the nearest
  real pause and checks it against the captions, flagging anything doubtful.
- **Captions are not the audio.** The recordings carry a constant background
  drone, so "quiet" can't be judged by loudness alone. Cuts are checked
  against caption boundaries and by listening.
- **The crop must be worked out for each talk.** Reusing one talk's crop on
  another left the speaker off-centre.
- **Another speech-to-text model was tested** for more precise cut timing. It
  was no better and far slower, so it was dropped.
- **A scare: the finished-reels folder was found empty.** Nothing was really
  lost, since every reel could be rebuilt from its spec, and the cause turned
  out to be a deliberate clean-up. Hence the guardrail: check before assuming
  data is lost, and never delete with wildcards.
