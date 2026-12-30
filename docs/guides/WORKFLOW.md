# Workflow: how a talk becomes reels

This is the pipeline at a high level. How a reel should look is in
`STYLE.md`; the checks and safeguards are in `GUARDRAILS.md`. The exact
commands, settings and scripts are in `BUILD_GUIDE.md`, and the per-talk
spec file and caption rules are in `REEL_SPEC.md`.

```
 Talk link
    │
    ▼
 1. Download ──► 2. Transcript ──► 3. Pick moments ──► 4. Place cuts
                                                          │
    ┌─────────────────────────────────────────────────────┘
    ▼
 5. Build reel ──► 6. Check ──► 7. Schedule on YouTube ──► 8. Record
```

## 1. Download

The owner shares a YouTube link. One command (`new_talk.py`) first checks the talk has not been used before, then
downloads the **whole** talk once, never a trimmed piece. Every frame is scanned for glitches, such as black flashes or
placeholder cards, so no reel is cut across one.

## 2. Transcript

The words of the talk, with timings, are needed to find moments and write
subtitles.

- Usually this is **YouTube's own Kannada captions**, with YouTube's English
  translation as a rough guide.
- When a talk has no captions, a **dedicated Kannada speech-to-text model**
  writes the transcript instead (see `NOTES.md`).

## 3. Pick moments

The transcript is read in full to find moments that **stand on their own**:

- the speaker giving advice, or
- the high point of a story,

each **under 60 seconds** and ending on a complete thought. Passages that
attack others are skipped. One talk usually gives five to seven reels.

Since 29 Dec 2026 the picks are ranked **hook first**, because the channel's
own numbers show the breakouts are lessons and comforts a viewer can apply to
their own life, with a strong line in the first 2-3 seconds:

1. a hook line at the start that makes a stranger stop (a vivid question, a
   surprising claim, a short quote);
2. one clear idea the viewer can use or feel (comfort, advice, analogy,
   humour, a twist);
3. a clean ending on the punchline;
4. a clean transcript and no care issues.

Plot-only recaps of events are picked last. For each pick the shortlist also
gives a quote-led YouTube title, a first caption line that works as the hook,
and a one-line takeaway for the description.

## 4. Place the cuts

Each start and end is moved onto a **real pause** in the speech, measured from
the audio itself. That way a reel never starts or stops in the middle of a
word.

## 5. Build the reel

Each reel is written down as a short description: where it starts and ends,
its title, its subtitle lines with their timings, and its YouTube description
in English and Kannada. A builder then turns that into the finished video:

1. Cut the clip from the talk.
2. Reframe it to vertical around the speaker.
3. Add the title, the subtitles and the watermark.
4. Fade the start and end.

## 6. Check

Automatic checks run on every reel, then a person-style review: looking at
frames and listening to the start and end. See `GUARDRAILS.md`.

## 7. Schedule

Reels that pass are uploaded and scheduled on YouTube, **one reel per slot,
two a day**. YouTube releases them on its own. Reels up to 6 Jan 2027, 6 AM are
scheduled at 6 AM and 6 PM India time. From 6 Jan 2027, 1 PM (Kallapura Days 4
and 5 on) the slots are **1 PM and 7 PM India time**, because the channel's
audience is most active 6-9 PM and very quiet 12-8 AM. New uploads are always
appended after the last booked reel. For a new
speaker or a new look, one reel is uploaded first for the owner to review,
and the rest follow once it's approved. After uploading, the schedule is read back from YouTube and each video is
checked to have finished processing. Instagram is posted by hand.

## 7a. One command for each half

`new_talk.py` does the first half (check the talk is new, download, scan, frames, transcript, shortlist brief) and stops
for the owner's review. `finish_talk.py` does the second half once the shortlist is approved and the spec is written
(check, build, check, upload, read the schedule back, record). Each stops at the first failure and never publishes at
once or touches a video that is already live.

## 8. Record

Each reel's link goes into `SOURCES.md`, and anything learned goes into
`CHANGELOG.md`.
