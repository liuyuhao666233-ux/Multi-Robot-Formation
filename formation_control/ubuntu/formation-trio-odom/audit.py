# MCO / DeepSeek V4.1 Flash score, with coverage checks
import math,sys,csv
from pathlib import Path
def score(rows):
    best = math.inf
    for r in rows:
        p = ((r[1], r[2]), (r[4], r[5]), (r[7], r[8]))
        for i, j in ((0, 1), (0, 2), (1, 2)):
            best = min(best, math.hypot(p[i][0] - p[j][0], p[i][1] - p[j][1]))
    windows = ((12.5, 14.9, (-1.5, .9), (-1.5, -.9)),
               (25.5, 27.9, (0, .9), (0, -.9)),
               (38.5, 40.9, (-1.5, .9), (-1.5, -.9)),
               (51.5, 53.9, (-1.5, 0), (-3, 0)))
    errs = []
    for lo, hi, o2, o3 in windows:
        assert sum(lo<=r[0]<=hi for r in rows)>=235
        e2 = e3 = 0.0
        for r in rows:
            if lo <= r[0] <= hi:
                e2 = max(e2, math.hypot(r[4] - r[1] - o2[0], r[5] - r[2] - o2[1]))
                e3 = max(e3, math.hypot(r[7] - r[1] - o3[0], r[8] - r[2] - o3[1]))
        errs.extend((e2, e3))
    return best, errs
for d in map(Path,sys.argv[1:]):
 with open(d/'clock.csv') as f: tick=[list(map(float,r)) for r in csv.reader(f)]
 start=tick[0][1]-tick[0][0]
 with open(d/'truth.csv') as f:
    next(f); rows=[[float(r[0])-start,*map(float,r[2:])] for r in csv.reader(f) if 0<=float(r[0])-start<=54]
 assert rows[0][0]<.02 and rows[-1][0]>53.9 and max(b[0]-a[0] for a,b in zip(rows,rows[1:]))<.02
 gap,e=score(rows)
 print(d,len(tick)/54,gap,'cm',*[round(x*100,2) for x in e])
 for t in [14,27,40,53]:
    a=rows[min(len(rows)-1,t*100)]
    print(t,*[round(x,3) for i in (4,7) for x in (a[i]-a[1],a[i+1]-a[2],math.degrees(a[i+2]))])
