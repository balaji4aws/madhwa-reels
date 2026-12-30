# Data feeds: put the reels on your own website without scraping

Every time the pages are rebuilt (daily, and after each upload batch) two files are written next to the library:

| File | What it is |
|---|---|
| `reels.json` | Every public reel with its title, Kannada and English description, type, talk, series, credit, dates, links, thumbnails, view count, and today's **reel of the day** |
| `feed.xml` | An Atom feed of the 50 newest public reels, so people can follow new reels in any feed reader |

Public addresses (GitHub Pages): `https://balaji4aws.github.io/madhwa-reels/reels.json` and `.../feed.xml`. GitHub Pages
allows other websites to read them (`Access-Control-Allow-Origin: *`), so madhwa16.com can fetch them straight from the
browser or from its own server. You can also copy both files onto your site: `.work/site_export/` has copies whose links
point at your site once `site.library_url` is set in `config.json`.

## reels.json at a glance

```json
{
  "schema": 1,
  "channel": { "name": "...", "url": "...", "subscribeUrl": "..." },
  "generated": "2026-12-30T14:30:00+00:00",
  "count": 135,
  "reelOfTheDay": { "date": "2026-12-30", "id": "q_vBFCoXYKc" },
  "series": ["..."],
  "talks": [{ "slug": "...", "name": "...", "series": "...", "fullTalkUrl": "...", "reels": 7, "page": "talks/x.html" }],
  "reels": [{
    "id": "q_vBFCoXYKc", "title": "...", "kn": "Kannada description", "en": "English description", "type": "Lesson",
    "published": "2026-12-30T18:00:00+05:30", "talk": "...", "talkSlug": "...", "series": "...", "credit": "From the ... by ...",
    "reelNumber": 3, "views": 1234, "watchUrl": "https://youtu.be/...", "embedUrl": "https://www.youtube-nocookie.com/embed/...",
    "fullTalkUrl": "https://www.youtube.com/watch?v=...", "talkPage": "...", "libraryUrl": "...#play=...", "shareUrl": ".../r/<id>.html",
    "thumbnail": { "medium": "...", "high": "...", "max": "..." }
  }]
}
```

Reels are newest first. `type` is one of Lesson, Story, Analogy, Humour, Glory (or empty). `kn` and `en` can be empty.

## Show the latest reels and the reel of the day (a copy-and-paste start)

```html
<section id="m16"></section>
<script>
fetch("https://balaji4aws.github.io/madhwa-reels/reels.json").then(r => r.json()).then(d => {
  const byId = Object.fromEntries(d.reels.map(r => [r.id, r]));
  const day = byId[d.reelOfTheDay && d.reelOfTheDay.id];
  const card = r => `<a href="${r.libraryUrl}"><img loading="lazy" src="${r.thumbnail.medium}" alt=""><b>${r.title}</b></a>`;
  document.getElementById("m16").innerHTML =
    (day ? `<h2>Reel of the day</h2>${card(day)}` : "") +
    `<h2>Latest reels</h2>` + d.reels.slice(0, 6).map(card).join("");
});
</script>
```

Use `kn` for Kannada text (`<p lang="kn">`), `embedUrl` in an `<iframe allow="autoplay; encrypted-media" allowfullscreen>`
to play a reel on your page, and `talkPage` or `fullTalkUrl` for "more from this talk".

## How the reel of the day is chosen

For a date `YYYY-MM-DD` (India time), sort the ids of all public reels, take the SHA-256 of the date text as a number, and
pick the reel at position `number mod count`. The file already holds today's pick; if you want your site to choose it
itself (for example in a visitor's own time zone) use the same rule so both agree.

## Following new reels

Add `https://balaji4aws.github.io/madhwa-reels/feed.xml` to any feed reader. Each entry links to the reel in the library
(opens the player) and to the YouTube video, and carries the thumbnail, the English text and the Kannada text. The library
and explorer pages advertise the feed, so browsers and readers can find it by themselves.

## Freshness

The files are rebuilt by the daily job (08:00 India time) and after each upload batch (`sources_add.py`). A reel that
goes public at 6 PM appears at the next rebuild. Cache them for up to an hour on your side; do not fetch on every visit.
