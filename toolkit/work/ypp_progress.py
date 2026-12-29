#!/usr/bin/env python3
"""Read-only: where the channel stands against YPP thresholds (subs, 90-day Shorts views, 12-month watch hours, long-form)."""
import sys, os, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y
from googleapiclient.discovery import build

yt = y.get_service()
an = build("youtubeAnalytics", "v2", credentials=yt._http.credentials, cache_discovery=False)
ch = yt.channels().list(part="statistics,snippet,status", mine=True).execute()["items"][0]
st = ch["statistics"]
print("channel:", ch["snippet"]["title"], "| subs", st.get("subscriberCount"), "| videos", st.get("videoCount"), "| lifetime views", st.get("viewCount"))
today = datetime.date.today()
def q(start, filt=None, metrics="views,estimatedMinutesWatched,subscribersGained,subscribersLost"):
    kw = dict(ids="channel==MINE", startDate=start.isoformat(), endDate=today.isoformat(), metrics=metrics)
    if filt: kw["filters"] = filt
    return an.reports().query(**kw).execute()["rows"][0]
d90 = today - datetime.timedelta(days=90)
d365 = today - datetime.timedelta(days=365)
for name, filt in (("all", None), ("Shorts", "creatorType==SHORTS"), ("long-form", "creatorType==VIDEO_ON_DEMAND")):
    try:
        r90 = q(d90, filt); r365 = q(d365, filt)
        print(f"{name:10} last 90d: views {r90[0]:>9,}  hours {r90[1]/60:>8,.1f}  | last 365d: views {r365[0]:>9,} hours {r365[1]/60:>8,.1f}  net subs 365d {r365[2]-r365[3]}")
    except Exception as e:
        print(name, "error", str(e)[:120])
