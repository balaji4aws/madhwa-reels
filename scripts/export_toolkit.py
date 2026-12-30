#!/usr/bin/env python3
"""Maintainer script: copy the working scripts into toolkit/ (what gets published), after checking nothing private leaks.

Working folders (git-ignored)  ->  toolkit/ (tracked)
  .tools/*.py                  ->  toolkit/tools/        (local_fonts.py is replaced by local_fonts.example.py)
  .upload/*.py, SETUP.md       ->  toolkit/upload/       (never client_secret.json, token.json, ledger or logs)
  .assets/make_watermark.py    ->  toolkit/assets/       (never fonts or the channel icon)
  .work/<helper>.py            ->  toolkit/work/         (a fixed list of reusable helpers, not per-talk files)
Fails (and writes nothing) if any file mentions a personal path or a secret-looking string.
"""
import os, re, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "toolkit")
TOOLS_SKIP = {"local_fonts.py", "spec_common.py", "ypp_progress.py"}          # fonts are local; spec_common is a legacy, channel-specific helper
WORK = ["dips.py", "quiet_dip.py", "first_words.py", "transcribe_talk.py", "build_transcript.py", "vtt_cues.py",
        "sources_add.py", "sources_sync_public.py", "sources_update.py", "list_sched.py", "daily_counts.py",
        "channel_stats.py", "channel_stats2.py", "pace_check.py", "title_patterns.py",
        "retitle.py", "build_sources_graph.py", "graph_template.html", "library_template.html", "make_explorer_preview.py", "embed_fix.py", "check_processing.py", "new_talk.py", "finish_talk.py", "speaker_check.py", "dup_moments.py", "refresh_site.py", "reel_health.py", "site_pages.py", "page_template.html", "daily_share.py", "share_cards.py", "loudness_check.py", "playlists.py", "talk_template.html", "sw_template.js", "manifest_template.json", "make_pwa_icons.py", "embeddable_check.py"]
import getpass
_ME = [re.escape(x) for x in {getpass.getuser(), os.path.basename(os.path.expanduser("~"))} if x]
# private paths, this computer's user name, and secret-looking strings
BAD = re.compile("|".join([r"/Users/", r"/home/\w+/", r"C:\\Users"] + _ME + [r"AIza", r"ya29\.", r"GOCSPX", r'refresh_token"\s*:']), re.I)
ALLOW_LINES = re.compile(r"client_secret\.json")           # the file NAME may be mentioned in docs and code

plan = []
def add(src, dst):
    plan.append((os.path.join(ROOT, src), os.path.join(OUT, dst)))

for f in sorted(os.listdir(os.path.join(ROOT, ".tools"))):
    if f.endswith(".py") and f not in TOOLS_SKIP:
        add(f".tools/{f}", f"tools/{f}")
for f in ("youtube_upload.py", "upload_batch.py", "SETUP.md"):
    add(f".upload/{f}", f"upload/{f}")
add(".assets/make_watermark.py", "assets/make_watermark.py")
for f in WORK:
    add(f".work/{f}", f"work/{f}")

problems = []
for src, dst in plan:
    if not os.path.exists(src):
        problems.append(f"missing {src}")
        continue
    for n, line in enumerate(open(src, encoding="utf-8", errors="ignore"), 1):
        if BAD.search(line) and not ALLOW_LINES.search(line):
            problems.append(f"{os.path.relpath(src, ROOT)}:{n}: {line.strip()[:90]}")
if problems:
    print("NOT EXPORTED. Fix these first:")
    print("\n".join(problems))
    sys.exit(1)

if os.path.isdir(OUT):
    for sub in ("tools", "upload", "assets", "work"):
        shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
for src, dst in plan:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
# fonts are never published: ship an example that the installer rewrites
open(os.path.join(OUT, "tools", "local_fonts.example.py"), "w", encoding="utf-8").write(
    '"""Font file locations on this computer. scripts/install.py --fonts writes the real .tools/local_fonts.py."""\n'
    'import os\n_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".assets", "fonts")\n'
    'FONT_BOLD = os.path.join(_F, "NotoSans-Variable.ttf")        # older looks only\n'
    'FONT_GEO_BOLD = os.path.join(_F, "NotoSans-Variable.ttf")    # older looks only\n'
    'FONT_KN_BOLD = os.path.join(_F, "NotoSansKannada-Variable.ttf")  # bilingual look only\n')
print(f"exported {len(plan)} files to {os.path.relpath(OUT, ROOT)}/")
