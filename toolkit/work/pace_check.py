#!/usr/bin/env python3
"""Per publish-week: reels posted, total/median/mean views, and the top reel's share (from channel_stats.txt)."""
import re, os, statistics, datetime, collections
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for line in open(os.path.join(HERE, "channel_stats.txt"), encoding="utf-8"):
    m = re.match(r"(\d{4}-\d\d-\d\d) (\S{11}) +(\d+) ", line)
    if m:
        rows.append((m[1], int(m[3])))
wk = collections.defaultdict(list)
for d, v in rows:
    dt = datetime.date.fromisoformat(d)
    wk[dt - datetime.timedelta(days=(dt.weekday() + 1) % 7)].append(v)  # week starts Sunday
print("week(Sun)   n  total   median  mean  topshare")
for k in sorted(wk):
    v = wk[k]
    print(k, f"{len(v):>3} {sum(v):>8} {round(statistics.median(v)):>6} {round(sum(v)/len(v)):>6}  {max(v)/sum(v):.0%}")
