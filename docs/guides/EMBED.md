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

## What each reel card offers

Hover (or tap) to preview, click to open the reel on YouTube, **Full talk** opens the original talk, and **Share** shares
a link (the page's own `#play=` link, or the plain YouTube link when the library is embedded in another site). A red
**Subscribe on YouTube** button sits at the top of the library.

## Keeping it fresh

The library lists reels as they go public. After new reels are published, rebuild and re-publish `docs/library.html`. An iframe pointing at GitHub Pages picks up the new version by itself. A copied file has to be copied again.
