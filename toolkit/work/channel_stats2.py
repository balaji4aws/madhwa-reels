#!/usr/bin/env python3
"""Read-only: traffic-source split for viral vs normal reels + summary stats."""
import sys, os, re, datetime, statistics
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".upload"))
import youtube_upload as y
from googleapiclient.discovery import build

rows = []
for line in open(os.path.join(HERE, "channel_stats.txt"), encoding="utf-8"):
    m = re.match(r"(\d{4}-\d\d-\d\d) (\S{11}) +(\d+) +(\d+)s +(\d+)% +(\d+) +(\d+) +(\d+) +(\d+)", line)
    if m:
        rows.append(dict(date=m[1], id=m[2], views=int(m[3]), dur=int(m[4]), pct=int(m[5]), likes=int(m[6]), cmt=int(m[7]), shr=int(m[8]), subs=int(m[9]), title=line[60:].strip()))
tot = sum(r["views"] for r in rows)
vs = sorted((r["views"] for r in rows), reverse=True)
print("reels", len(rows), "total views", tot, "median", statistics.median(vs), "mean", round(tot / len(rows)))
for k in (3, 6, 10):
    print(f"top {k} share of views: {sum(vs[:k]) / tot:.0%}")
print("reels >=10k views:", sum(v >= 10000 for v in vs), "| >=1k:", sum(v >= 1000 for v in vs), "| <200:", sum(v < 200 for v in vs))
big = [r["id"] for r in rows if r["views"] >= 75000]
rest = [r["id"] for r in rows if r["views"] < 75000]
yt = y.get_service()
an = build("youtubeAnalytics", "v2", credentials=yt._http.credentials, cache_discovery=False)
end = datetime.date.today().isoformat()
for name, ids in (("VIRAL(>=75k)", big), ("REST", rest)):
    for dim in ("insightTrafficSourceType", "subscribedStatus"):
        r = an.reports().query(ids="channel==MINE", startDate="2026-10-01", endDate=end, metrics="views,estimatedMinutesWatched",
                               dimensions=dim, filters="video==" + ",".join(ids), sort="-views").execute()
        t = sum(x[1] for x in r.get("rows", [])) or 1
        print(name, dim, [(x[0], f"{x[1] / t:.0%}") for x in r.get("rows", [])])
# Dec Sundarakanda vs earlier
def grp(f):
    g = [r for r in rows if f(r)]
    return len(g), round(statistics.median([r["views"] for r in g])) if g else 0
print("pub in Nov (n, median views):", grp(lambda r: r["date"] < "2026-12-01"))
print("pub in Dec (n, median views):", grp(lambda r: r["date"] >= "2026-12-01"))
print("avg like rate viral:", round(100 * sum(r["likes"] for r in rows if r["id"] in big) / sum(r["views"] for r in rows if r["id"] in big), 2), "% | rest:", round(100 * sum(r["likes"] for r in rows if r["id"] in rest) / sum(r["views"] for r in rows if r["id"] in rest), 2), "%")
print("share rate viral:", round(100 * sum(r["shr"] for r in rows if r["id"] in big) / sum(r["views"] for r in rows if r["id"] in big), 2), "% | rest:", round(100 * sum(r["shr"] for r in rows if r["id"] in rest) / sum(r["views"] for r in rows if r["id"] in rest), 2), "%")
