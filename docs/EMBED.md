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

## Keeping it fresh

The library lists reels as they go public. After new reels are published, rebuild and re-publish `docs/library.html`. An iframe pointing at GitHub Pages picks up the new version by itself. A copied file has to be copied again.
