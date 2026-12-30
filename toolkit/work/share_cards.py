#!/usr/bin/env python3
"""A 1200 x 630 preview picture for every reel, so a shared link looks right in WhatsApp, Telegram and similar apps.

Used by build_sources_graph.py. On its own:  python3 .work/share_cards.py [--force] [VIDEO_ID ...]

Each card shows the reel's own frame (the YouTube thumbnail), its title, the first line of its Kannada description when
there is one, the talk and the channel. Cards are saved in docs/share/<id>.jpg and only made once per reel (--force
remakes them). The frame is downloaded from YouTube once and kept in .work/share_cache/. Needs Pillow (with raqm for
Kannada) and an internet connection the first time.
"""
import io, json, os, re, sys, textwrap, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "docs", "share")
CACHE = os.path.join(ROOT, ".work", "share_cache")
W, H = 1200, 630
BG, ACC, INK, MUTE = (14, 19, 25), (245, 166, 35), (233, 238, 244), (146, 162, 180)


def _fonts():
    from PIL import ImageFont
    sys.path.insert(0, os.path.join(ROOT, ".tools"))
    noto = os.path.join(ROOT, ".assets", "fonts", "NotoSans-Variable.ttf")
    try:
        from local_fonts import FONT_BOLD, FONT_KN_BOLD
    except Exception:
        FONT_BOLD, FONT_KN_BOLD = None, None

    def latin(size, bold=True):
        for p in (noto, FONT_BOLD, "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
            if p and os.path.exists(p):
                f = ImageFont.truetype(p, size)
                if p == noto and bold:
                    try:
                        f.set_variation_by_name("Bold")
                    except Exception:
                        pass
                return f
        return ImageFont.load_default()

    def kannada(size):
        for p, idx in ((FONT_KN_BOLD, 6), ("/System/Library/Fonts/NotoSansKannada.ttc", 6), ("/usr/share/fonts/truetype/noto/NotoSansKannada-Bold.ttf", 0)):
            if p and os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size, index=idx, layout_engine=ImageFont.Layout.RAQM)
                except Exception:
                    continue
        return None
    return latin, kannada


def _wrap(draw, text, font, width, max_lines):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" ,.;:") + "…"
    return lines


def _frame(vid):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, vid + ".jpg")
    if not os.path.exists(p):
        for q in ("maxresdefault", "hqdefault"):
            try:
                data = urllib.request.urlopen(urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/{q}.jpg", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()
                if len(data) > 5000:
                    open(p, "wb").write(data)
                    break
            except Exception:
                continue
    return p if os.path.exists(p) else None


THUMBS = os.path.join(ROOT, "docs", "thumb")


def make_thumb(vid, force=False):
    """A small 300 x 533 WebP of the reel's frame (about 11 KB) for the library cards, instead of YouTube's 1280 x 720 picture (about 75 KB)."""
    out = os.path.join(THUMBS, vid + ".webp")
    if os.path.exists(out) and not force:
        return out
    fp = _frame(vid)
    if not fp:
        return None
    from PIL import Image
    im = Image.open(fp).convert("RGB")
    if im.width > im.height:                                   # YouTube's picture of a vertical reel has black bars at the sides
        w = int(im.height * 9 / 16)
        im = im.crop(((im.width - w) // 2, 0, (im.width + w) // 2, im.height))
    im = im.resize((300, int(300 * im.height / im.width)), Image.LANCZOS)
    os.makedirs(THUMBS, exist_ok=True)
    im.save(out, "WEBP", quality=72, method=6)
    return out


def make_card(vid, title, talk, kn="", channel="Madhwa16", force=False):
    out = os.path.join(OUT, vid + ".jpg")
    if os.path.exists(out) and not force:
        return out
    from PIL import Image, ImageDraw
    fp = _frame(vid)
    if not fp:
        return None
    latin, kannada = _fonts()
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    th = Image.open(fp).convert("RGB")
    if th.width > th.height:                                  # an old 16:9 frame: take the middle strip
        w = int(th.height * 9 / 16)
        th = th.crop(((th.width - w) // 2, 0, (th.width + w) // 2, th.height))
    th = th.resize((int(H * th.width / th.height), H), Image.LANCZOS)
    im.paste(th, (0, 0))
    x0 = th.width + 48
    tw = W - x0 - 48
    d.rectangle([x0 - 24, 70, x0 - 20, H - 70], fill=ACC)
    d.text((x0, 62), (channel + " · REEL").upper(), font=latin(26), fill=ACC)
    f = latin(60)
    lines = _wrap(d, title, f, tw, 3)
    y = 112
    for line in lines:
        d.text((x0, y), line, font=f, fill=INK)
        y += 74
    kf = kannada(34)
    first = re.split(r"(?<=[.?!।])\s", kn.strip())[0] if kn else ""
    if kf and first:
        kl = _wrap(d, first, kf, tw, 2)
        y += 14
        for line in kl:
            d.text((x0, y), line, font=kf, fill=(200, 210, 222))
            y += 50
    d.text((x0, H - 128), talk, font=latin(26, bold=False), fill=MUTE)
    pill = "Tap to watch"
    pf = latin(30)
    pw = int(d.textlength(pill, font=pf)) + 96
    d.rounded_rectangle([x0, H - 86, x0 + pw, H - 36], radius=25, fill=ACC)
    d.polygon([(x0 + 26, H - 74), (x0 + 26, H - 48), (x0 + 48, H - 61)], fill=(17, 17, 17))      # a play triangle (the font has no such glyph)
    d.text((x0 + 66, H - 80), pill, font=pf, fill=(17, 17, 17))
    os.makedirs(OUT, exist_ok=True)
    im.save(out, "JPEG", quality=82, optimize=True)
    return out


if __name__ == "__main__":
    force = "--force" in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith("--")]
    p = os.path.join(ROOT, "docs", "reels.json")
    data = json.load(open(p, encoding="utf-8"))
    n = 0
    for r in data["reels"]:
        if ids and r["id"] not in ids:
            continue
        if make_card(r["id"], r["title"], r["talk"], r.get("kn", ""), data["channel"]["name"], force):
            n += 1
    print(f"{n} share cards in docs/share/")
