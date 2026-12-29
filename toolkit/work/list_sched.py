import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, ".upload"))
sys.path.insert(0, os.path.join(ROOT, ".tools"))
import youtube_upload as U
from datetime import datetime, timedelta, timezone
from project_config import tz

ist = tz()
now = datetime.now(ist)
yt = U.get_service()
ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, token = [], None
while True:
    r = yt.playlistItems().list(part="contentDetails", playlistId=uploads,
                                maxResults=50, pageToken=token).execute()
    ids += [it["contentDetails"]["videoId"] for it in r["items"]]
    token = r.get("nextPageToken")
    if not token:
        break
rows, pub = [], []
for i in range(0, len(ids), 50):
    r = yt.videos().list(part="status,snippet", id=",".join(ids[i:i+50])).execute()
    for v in r["items"]:
        pa = v["status"].get("publishAt")
        t = v["snippet"]["title"][:50]
        if pa:
            w = datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ist)
            if w > now:
                rows.append((w, v["id"], v["status"]["privacyStatus"], t))
        pub.append((v["snippet"]["publishedAt"], v["id"], v["status"]["privacyStatus"], t))
rows.sort()
print("NOW", now.strftime("%Y-%m-%d %H:%M IST"))
print("STILL SCHEDULED (future publishAt):", len(rows))
for w, vid, p, t in rows:
    print(w.strftime("%Y-%m-%d %H:%M"), vid, p, t)
pub.sort(reverse=True)
print("MOST RECENT 4 UPLOADS:")
for a, vid, p, t in pub[:4]:
    print(a, vid, p, t)
