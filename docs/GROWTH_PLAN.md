# Growth plan and one-month review (started 29 Dec 2026, review 29 Jan 2027)

Goal: grow Madhwa16 toward YouTube Partner Program (YPP) monetization.
Raw baseline data: `docs/growth/baseline_channel_stats_2026-12-29.txt` (per-reel views, retention, likes, shares, subs).
Scripts (read-only): `.work/channel_stats.py`, `.work/channel_stats2.py`, `.work/pace_check.py`, `.work/title_patterns.py`, `.work/ypp_progress.py`.

## Baseline on 29 Dec 2026

| Item | Value |
|---|---|
| Subscribers | 2,810 (YPP needs 1,000: met) |
| Public Shorts views, last 90 days | about 2.0M (YPP Shorts path needs 10M in 90 days) |
| Long-form watch hours, last 12 months | almost none (4,000 needed on the long-form path; Shorts hours do not count) |
| Public reels | 98 (94 parsed) |
| Views are concentrated | top 6 reels = 86% of views; median reel 170 views; 55 of 94 under 200 |
| December cohort (42 reels) | median 82 views; 6 of 42 (14%) reached 1,000 views |
| Subscribers per 1,000 views | about 1 |
| Audience | India 99%, age 45+ about 65%, 55+ about 46%; Shorts feed about 90% of views; 99% non-subscribers |
| Posting slots | 6 AM and 6 PM IST |

## Changes made (and still to do)

| # | Change | Status |
|---|---|---|
| 1 | Quote-led YouTube titles for Day 3 reels (7 reels, publish 3-6 Jan). Day 2 reels (publish 30 Dec - 2 Jan) keep statement titles as the control group | done 29 Dec |
| 2 | New publish slots 1 PM and 7 PM IST for everything uploaded from Day 4 on (queue appends after 6 Jan 6 AM). Days 1-3 stay at 6 AM / 6 PM | done 29 Dec (`.upload/youtube_upload.py`) |
| 3 | Pick reels by "viewer-applicable lesson" first (comfort, advice, analogy, humour), fewer plot recaps. Hook line first | applies from Day 4 shortlists |
| 4 | Quote-led on-screen title and first caption line (the feed viewer reads these) | from Day 4 |
| 5 | Add a "Takeaway" line and series label to each description (value layer, no voice needed) | from Day 4 |
| 6 | Test a spoken or end-card subscribe line on 3 reels only | to do |
| 7 | Playlist per talk and link from description | to do |
| 8 | Long-form route (see below) | later, when the owner has time |
| 9 | Tag all reels by type (lesson, plot, humour, advice, analogy) and compare | to do |

Note: pinned comments cannot be set through the API (Studio only), so they stay manual.

## Status on 29 Dec 2026
- All five Kallapura-series talks (Days 1-5) are built and scheduled; the queue runs to 12 Jan 2027, 7 PM IST.
- Day 3 titles are quote-led; Day 2 keeps statement titles as the control. Day 4 and 5 use hook-first picks, quote-led titles and a Takeaway line, at 1 PM / 7 PM IST.
- Day 5 is credited to Vid. Kallapura Pavamanachar (confirmed by the owner on 29 Dec).
- One-month review: 29 Jan 2027, 10 AM IST (scheduled job).

## Policy risk (read before applying to YPP)
The reused-content policy (support.google.com/youtube/answer/1311392) says clips from other creators need substantial added value, and that permission from the original creator does not exempt a channel. Reviewers look at the main theme, most viewed and newest videos. This is the main risk to monetization. The owner has little time to add his own voice, so the added value is written: translation, a takeaway line and context in each description. Keep the channel About section honest about what the channel is. Copyright claims or strikes would also block monetization, so keep the channel free of them.

## Success rules for the one-month review (29 Jan 2027)
Compare cohorts published 3 Jan - 25 Jan 2027 against the December baseline above. Judge each reel at least 10-14 days after publishing (88% of breakout views come after day one).

- WORKED if the new cohort has a median of at least 160 views (2x baseline) OR at least 25% of reels reach 1,000 views (baseline 14%).
- YET TO WORK if it is between baseline and those marks. Keep going, and change one thing at a time.
- DID NOT WORK if it is at or below baseline. Revisit topic selection first, then titles.
- Title test: Day 3 (quote-led) vs Day 2 (statement). A difference of under about 2x between cohorts of 7 is noise.
- Slot test: reels from Day 4 on (1 PM / 7 PM) vs earlier (6 AM / 6 PM), same caveat.
- Also report: subscribers, 90-day Shorts views vs 10M, any long-form hours, and whether any breakout (above 10k) came from the new cohort.

## Long-form route (to start later)
Needed: 4,000 public long-form watch hours in 12 months (Shorts hours do not count), or 10M Shorts views in 90 days.
Rough size: at 5 minutes watched per view, 4,000 hours is about 48,000 views a year (about 130 a day). At 15 minutes it is about 16,000.
Order of ideas, cheapest first:
1. 8-12 minute "best of the talk" cuts with English subtitles, chapters and a takeaway list, built by the same pipeline.
2. Full-talk uploads with English subtitles and chapters (reuse risk is highest here).
3. Owner commentary or explained episodes (strongest for the policy, needs his time).
Link each reel to its long-form video using the "related video" option in Studio (manual).
