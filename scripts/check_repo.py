#!/usr/bin/env python3
"""Quick health check of the repository itself (used by the GitHub check, and handy before you push):
  1. every Python file compiles;
  2. every relative link in the Markdown files points at a file that exists;
  3. no login or private file is tracked by git (client_secret.json, token.json, config.json, cookies, talks, videos).
Exit code 1 if anything is wrong."""
import ast, glob, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
bad = 0

try:
    TRACKED = subprocess.run(["git", "ls-files"], cwd=ROOT, text=True, capture_output=True, check=True).stdout.splitlines()
except Exception:
    TRACKED = None
    print("(not a git checkout: checking every file here, and skipping the tracked-files check)")


def files(ext):
    if TRACKED is not None:
        return [os.path.join(ROOT, f) for f in TRACKED if f.endswith(ext)]
    return [p for p in glob.glob(os.path.join(ROOT, "**", "*" + ext), recursive=True) if "/.venv/" not in p and "/.git/" not in p]


for p in files(".py"):
    try:
        ast.parse(open(p, encoding="utf-8").read(), p)
    except SyntaxError as e:
        print("PYTHON ERROR:", e, "in", os.path.relpath(p, ROOT))
        bad += 1

for p in files(".md"):
    for m in re.finditer(r"\]\(([^)#\s][^)\s]*)\)", open(p, encoding="utf-8").read()):
        t = m.group(1)
        if re.match(r"[a-z]+:", t) or t.startswith("mailto"):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), t.split("#")[0].split("?")[0]))):
            print("BROKEN LINK:", os.path.relpath(p, ROOT), "->", t)
            bad += 1

if TRACKED is not None:
    for f in TRACKED:
        n = os.path.basename(f).lower()
        if n in ("client_secret.json", "token.json", "config.json", "upload_log.tsv", "schedule_ledger.json", "cookies.txt") or re.search(r"\.(mp4|mov|mkv|webm|wav|mp3|ttf|otf)$", n):
            print("PRIVATE OR LARGE FILE TRACKED:", f)
            bad += 1

print("OK: the repository looks healthy." if not bad else f"{bad} problem(s).")
sys.exit(1 if bad else 0)
