# Putting the reel library on another website

The library (`docs/library.html`) is one self-contained file. It needs no server, no build step and no other file from this repo. It loads thumbnails from YouTube (`i.ytimg.com`) and plays hover previews from `youtube-nocookie.com`.

There are two ways to host it. Both work on madhwa16.com.

## Option 1: embed it in a page (an iframe)

Paste this where the library should appear:

```html
<iframe id="m16-library"
  src="https://balaji4aws.github.io/madhwa-reels/library.html?embed=1"
  title="Madhwa16 reel library"
  allow="autoplay; encrypted-media"
  loading="lazy"
  style="width:100%;border:0;min-height:800px"></iframe>
<script>
  // grows the frame to fit the library, so the page scrolls instead of the frame
  addEventListener("message", function (e) {
    if (e.data && e.data.type === "madhwa16-library-height") {
      document.getElementById("m16-library").style.height = e.data.height + "px";
    }
  });
</script>
```

`allow="autoplay"` is required. Without it the hover preview does not play.

Optional settings, added to the `src` address:

| Setting | Example | Effect |
|---|---|---|
| `embed=1` | `?embed=1` | Hides the "Madhwa16 reels" title and the Library | Explorer toggle, and makes the background transparent, so the host page shows through |
| `theme` | `&theme=light` | Forces light or dark (default: dark; visitors can still toggle it) |
| `series` | `&series=Sundarakanda` | Opens with only the series whose name contains that text |
| `sort` | `&sort=new` | `views`, `new`, `old`, `shares` or `shuffle` |
| `q` | `&q=hanuman` | Opens with a search already typed |

## Option 2: host the file itself

Copy `docs/library.html` to the site (for example `https://madhwa16.com/reels/`) and link to it or embed it from there. The file works on any domain. Nothing in it points back to GitHub.

## If the site restricts what pages may load

Some sites send a Content-Security-Policy. The library needs:

- `img-src`: `https://i.ytimg.com`
- `frame-src`: `https://www.youtube-nocookie.com` (and `https://balaji4aws.github.io` for Option 1)
- inline scripts and styles allowed, or a nonce added to the two inline blocks

## The four pages for madhwa16.com (a PWA)

| Page on madhwa16.com | Address to show (add `embed=1` so the page drops its own title and toggle) |
|---|---|
| Reel library | `library.html?embed=1` |
| Explorer, tree | `index.html?embed=1&v=tree` |
| Explorer, timeline | `index.html?embed=1&v=scatter` |
| Explorer, table | `index.html?embed=1&v=table` |

The site's own menu replaces the Library | Explorer toggle and the Tree | Timeline | Table switch is still inside the
explorer. `v=` can also be written after a `#` (for example `index.html#v=scatter`), as on the public pages.

**Explorer needs a fixed height.** It is an app-style page that fills its frame, so give the frame a height, for
example `height: calc(100vh - 64px)` (64px for the site's header). The library instead grows to fit its content and tells
the host page its height (snippet above).

```html
<iframe src="https://balaji4aws.github.io/madhwa-reels/index.html?embed=1&v=tree"
  title="Madhwa16 explorer" allow="autoplay; encrypted-media" loading="lazy"
  style="width:100%;height:calc(100vh - 64px);border:0"></iframe>
```

### If the site is a PWA

- **Best: serve the files from madhwa16.com itself** (Option 2). They are plain files with no build step, so copy
  `library.html` and `index.html` into the site (for example `/reels/library.html` and `/reels/explorer.html`) and
  load them in an iframe or open them as pages. Same-origin files can be cached by the site's service worker, so the
  pages open instantly and the page shell works offline.
- **An iframe pointing at GitHub Pages** works while online, but the service worker cannot cache a cross-origin page,
  so that area is blank offline. Show a short "needs internet" message there.
- **What still needs the internet, even when the files are cached:** the reel thumbnails (`i.ytimg.com`) and the
  hover previews (`youtube-nocookie.com`). A service worker can store thumbnails as it goes ("cache, then update").
  Previews cannot be cached.
- **Phones:** a tap plays a preview, a second tap opens YouTube. In an installed PWA on iPhone, YouTube links open in
  an in-app sheet; that is normal.
- **Content-Security-Policy and the manifest:** nothing needs to change in the web app manifest. If the site sets a
  Content-Security-Policy, allow `img-src https://i.ytimg.com` and `frame-src https://www.youtube-nocookie.com`
  (and `https://balaji4aws.github.io` if you embed from GitHub Pages).
- **Colours:** the pages are dark by default (`theme=light` makes them light). They have a transparent background in
  embed mode, so they take the site's colour.
- **Updates:** when new reels go public the pages are rebuilt and pushed to GitHub. An iframe to GitHub Pages updates
  by itself. A copied file must be copied again.

## Being found by search engines (SEO)

**What the pages now contain.** Each page ships a plain HTML list of every public reel and talk (so a crawler sees
content even before any script runs), `VideoObject` markup for every public reel (title, description, thumbnail,
upload date, YouTube link), a proper title and description, and social-preview tags (`og:` tags with a thumbnail).
The scripts replace the list with the interactive view for people.

**An iframe does not give madhwa16.com the credit.** Search engines index an iframe's content under the address it
came from, not under the page that frames it. To make madhwa16.com the page that ranks, put the pages' own HTML on
madhwa16.com (Option 2), not an iframe to GitHub Pages.

### What to do on the madhwa16.com side

1. **Serve the pages as real, server-delivered HTML at their own addresses**, for example `/reels/` (library) and
   `/reels/explorer/` (explorer). If the PWA is a single-page app that builds every page in the browser, make sure
   these two routes return the page's HTML directly (copy the files in as static pages) so crawlers get the content.
   The ready-to-copy files are made by the build in `.work/site_export/`: `library.html`, `explorer.html` and, if the
   addresses below are set, `sitemap.xml`.
2. **Tell the build the final addresses**, in your `config.json`:
   `"site": { "library_url": "https://madhwa16.com/reels/", "explorer_url": "https://madhwa16.com/reels/explorer/" }`.
   The next build adds `<link rel="canonical">` (and `og:url`) to both pages and writes `sitemap.xml`. Copy the new files
   to the site. The GitHub Pages copies then point to madhwa16.com as the main version, so the two do not compete.
3. **Submit the sitemap.** Put `sitemap.xml` at the site root (or add its two addresses to the site's own sitemap),
   list it in `robots.txt` (`Sitemap: https://madhwa16.com/sitemap.xml`), and add the site in Google Search Console and
   Bing Webmaster Tools (verify ownership, submit the sitemap).
4. **Link to the pages from the home page and the menu** with plain links (`<a href="/reels/">`), not buttons that
   only work with JavaScript. Pages that nothing links to are rarely found.
5. **Check it:** run the page through Google's Rich Results Test and the URL Inspection tool in Search Console. The
   rich-results test should list "Video" items for the library.
6. **Refresh when reels go public.** The lists and markup are baked in at build time, so after new reels go public,
   rebuild and copy the new `library.html` and `explorer.html` (and the sitemap date updates).

**Honest limits.** The markup makes the pages eligible for video results; it does not guarantee ranking. The videos
themselves live on YouTube, so Google often shows the YouTube page for a video, and the pages here help most for
searches about the collection (for example the speaker's name, the talk, "Sundarakanda reels in Kannada"). The page text
is in English only; adding a Kannada title to each reel on the page would help Kannada searches.

## Install as an app (the standalone pages)

The pages on GitHub Pages are installable: on a phone, open the library and use "Add to Home Screen" (iPhone: Share, then
Add to Home Screen; Android: the install prompt or the browser menu). They have a manifest, icons from the channel picture,
and a small service worker (`sw.js`). After the first visit the page shell opens without internet, the newest copy is
fetched whenever you are online, and thumbnails you have seen are kept. Previews and the playing of reels still need the
internet.

The service worker only registers on the `github.io` pages. The copies in `.work/site_export/` do not register one and
have the manifest link removed, because madhwa16.com has its own manifest and service worker. Add these two pages to
that service worker's cache (cache-first or network-first for `library.html` and `explorer.html`) and cache thumbnails
from `i.ytimg.com` as they load.

## What changed for the website (30 Dec)

- **Pop-up player.** On the standalone pages and on any page of your own site that has the file (Option 2), clicking a reel
  plays it in a pop-up with Next, Previous, Share, Full talk and a link to the talk's page. Inside an iframe that is as tall
  as its content a pop-up cannot be centred, so there the click opens YouTube. If your iframe has a fixed height, add
  `player=1` to its address (`library.html?embed=1&player=1`) to use the pop-up.
- **Views on YouTube.** The pop-up starts the reel by itself, so watching feels smooth. YouTube says a play from an embedded
  player counts toward the official view count only when it is started with the player's own play button, so plays that
  start by themselves on the website may not add to the channel's view count. The silent preview on hover does not count.
- **Talk pages.** `.work/site_export/talks/` holds one page per talk (with its reels, credit and a link to the full talk). They
  link back to `../library.html`, so keep the folder next to `library.html`. They are in the sitemap when the addresses are set.
- **Language and reading options.** `library.html?lang=kn` opens with Kannada descriptions, and the page has a larger-text
  button and a high-contrast theme (`theme=contrast`). The Kannada button labels were written by an AI assistant: ask a
  Kannada speaker to read them (a short list in `.work/library_template.html`, the `L.kn` object).
- **Filters.** `type=Lesson`, `Story`, `Analogy`, `Humour` or `Glory` opens with one type selected.
- **Refresh.** A daily job rebuilds all of these. Copy the new files from `.work/site_export/` when you want the site to
  match.

## Share links that look right in WhatsApp

Each public reel has a small page, `r/<id>.html`, with the reel's own title, description and a 1200 x 630 picture
(`share/<id>.jpg`) in its social tags. The library's Share button shares that page's link, so WhatsApp, Telegram and
similar apps show a proper preview, and tapping it opens the reel in the pop-up player. `.work/site_export/` holds copies
(`r/` and `share/`) whose addresses use your site when `site.library_url` is set, so keep those two folders next to
`library.html`. `reels.json` carries each reel's `shareUrl`. `daily_share.py` writes today's reel as a message you can
paste into a group.

## The pages a new website needs

`.work/site_export/` also holds `about.html`, `speakers.html`, `contact.html` and `privacy.html`. Put them on madhwa16.com
(or copy their text into the site's own design), and link to them from the menu and the footer. The speakers page is made from
the data (speaker, institution, talks, link to each full talk). The other three are drafts in plain language: edit the text in
`.work/site_pages/*.html` and rebuild, and set `site.contact_email` in `config.json` so the contact page shows an address.
Until then it points to the channel's About tab on YouTube. The library's "Report a problem" link opens
`contact.html#reel=<id>`, so keep `contact.html` next to `library.html`.

## Putting the library under /reels/ on your site

Set `site.library_url` (for example `https://madhwa16.com/reels/`) and `site.contact_email` in `config.json`, rebuild, and copy the
whole folder `.work/site_export/` to the site. It is the library only (no Explorer) unless `site.explorer_url` is set. The folder
has its own `README.md` listing what the website must allow (no catch-all rewrite or service-worker fallback over `/reels/`,
a Referrer-Policy other than `no-referrer`, a Content-Security-Policy that allows YouTube's pictures and player). To copy the folder
automatically after each daily rebuild, set `site.deploy_command` (a shell command that copies `$M16_EXPORT_DIR`).

## What each reel card offers

Hover (or tap) to preview, click to open the reel on YouTube, **Full talk** opens the original talk, and **Share** shares
a link (the page's own `#play=` link, or the plain YouTube link when the library is embedded in another site). A red
**Subscribe on YouTube** button sits at the top of the library.

## Keeping it fresh

The library lists reels as they go public. After new reels are published, rebuild and re-publish `docs/library.html`. An iframe pointing at GitHub Pages picks up the new version by itself. A copied file has to be copied again.
