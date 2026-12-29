#!/usr/bin/env python3
"""Make a synthetic 28-second 1920x1080 "talk" and its spec, so you can test the whole pipeline without any real talk.

Usage: python3 scripts/make_test_clip.py
Writes .sources/test-talk/source.mp4 (moving test pattern + a tone that pauses for 0.8 s every 4.2 s, so the
cut-point tools have real pauses to find) and .work/test-talk/reels.json (copied from examples/reels.example.json).
Then: python3 .assets/make_watermark.py ; python3 .tools/reel_builder.py test-talk 01 ; python3 .tools/check_slug.py test-talk
"""
import os, shutil, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
out = os.path.join(ROOT, ".sources", "test-talk")
os.makedirs(out, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=25",
                "-f", "lavfi", "-i", "sine=frequency=180:sample_rate=48000",
                "-t", "28", "-af", "volume='if(lt(mod(t,4.2),3.4),0.5,0)':eval=frame",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                os.path.join(out, "source.mp4")], check=True)
work = os.path.join(ROOT, ".work", "test-talk")
os.makedirs(work, exist_ok=True)
shutil.copyfile(os.path.join(ROOT, "examples", "reels.example.json"), os.path.join(work, "reels.json"))
print("made .sources/test-talk/source.mp4 and .work/test-talk/reels.json\nnext:\n"
      "  python3 .assets/make_watermark.py\n  python3 .tools/reel_builder.py test-talk 01\n  python3 .tools/check_slug.py test-talk")
