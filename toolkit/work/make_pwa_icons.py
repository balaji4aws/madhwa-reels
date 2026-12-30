#!/usr/bin/env python3
"""Make the app icons for the installable pages from the channel icon (.assets/channel_icon_hi.jpg, or channel_icon.jpg).
Writes docs/img/icon-192.png, icon-512.png, icon-maskable-512.png (extra margin so phones can crop it) and apple-touch-icon.png."""
import os
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src = next((os.path.join(ROOT, ".assets", f) for f in ("channel_icon_hi.jpg", "channel_icon.jpg", "channels4_profile.jpg") if os.path.exists(os.path.join(ROOT, ".assets", f))), None)
if not src:
    raise SystemExit("no channel icon found in .assets/")
im = Image.open(src).convert("RGB")
out = os.path.join(ROOT, "docs", "img")
os.makedirs(out, exist_ok=True)
for name, size in (("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)):
    im.resize((size, size), Image.LANCZOS).save(os.path.join(out, name))
bg = im.getpixel((3, 3))
m = Image.new("RGB", (512, 512), bg)
inner = im.resize((360, 360), Image.LANCZOS)
m.paste(inner, (76, 76))
m.save(os.path.join(out, "icon-maskable-512.png"))
print("wrote icons from", os.path.basename(src))
