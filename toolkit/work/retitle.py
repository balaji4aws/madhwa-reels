#!/usr/bin/env python3
"""Change only the YouTube title of listed videos (keeps description, tags, schedule).
Usage: .upload/.venv/bin/python .work/retitle.py   (edit MAP below)"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".tools"))
from project_config import cfg
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y

SUFFIX = cfg["title_suffix"]
MAP = {
    "GRgBKejoZp0": "\u201cI Like Your House. Give It to Me,\u201d Said the Guru",
    "gfEA-OEnZZQ": "\u201cSeven Births Told Here,\u201d Read Vijayadasa's Board",
    "A8ihnRvdhV4": "\u201cIt's a Natural Diet, Swami,\u201d Said Indra",
    "MOCgVcQwz_g": "\u201cSala\u201d Means Loan. \u201cSaladu\u201d Means \u201cNot Enough.\u201d",
    "ba2ektM4XQg": "Kali Waited 12 Years for One Slip",
    "FO8AsVRpglI": "\u201cOur Child Must Have Left It Here.\u201d Take It Back Gently",
    "7BWpwLavQ-U": "\u201cI'm a Monkey. What Else Would I Break?\u201d Said Hanuman",
}
yt = y.get_service()
log = []
for vid, new in MAP.items():
    it = yt.videos().list(part="snippet,status", id=vid).execute()["items"][0]
    sn = it["snippet"]
    old = sn["title"]
    # keep the trailing hashtag block the uploader put in the title, if any
    tail = ""
    if " #" in old:
        tail = " #" + old.split(" #", 1)[1]
    title = new + SUFFIX + tail
    assert len(title) <= 100, (len(title), title)
    sn["title"] = title
    yt.videos().update(part="snippet", body={"id": vid, "snippet": {k: sn[k] for k in ("title", "description", "categoryId") if k in sn} | ({"tags": sn["tags"]} if "tags" in sn else {}) | ({"defaultLanguage": sn["defaultLanguage"]} if "defaultLanguage" in sn else {})}).execute()
    log.append({"id": vid, "old": old, "new": title})
    print(vid, "|", old, "->", title)
json.dump(log, open(os.path.join(HERE, "retitle_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
