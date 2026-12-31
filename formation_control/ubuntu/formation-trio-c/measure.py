import csv,sys,statistics
from pathlib import Path
from plan import *
from math import hypot
def residual(rows):
    targets = [(-1.5,.9,-1.5,-.9),(0,.9,0,-.9),(-1.5,.9,-1.5,-.9),(-1.5,0,-3,0)]
    errors = []
    for T, tg in zip((15,28,41,54), targets):
        win = [r for r in rows if T-0.5 <= r[0] < T]
        assert len(win) >= 48
        errors.append(max(max(hypot(r[1]-tg[0], r[2]-tg[1]), hypot(r[3]-tg[2], r[4]-tg[3])) for r in win))
    return errors
for arg in sys.argv[1:]:
 d=Path(arg)
 with open(d/'clock.csv') as f:t0,s=map(float,next(csv.reader(f)))
 with open(d/'truth.csv') as f:
    next(f); raw=[list(map(float,r)) for r in csv.reader(f)]
 rows=[];err=[];peak=[];before=[]
 for r in raw:
    t=r[0]-s+t0
    if not 0<=t<54:continue
    row=[t,r[5]-r[2],r[6]-r[3],r[8]-r[2],r[9]-r[3]]
    rows.append(row);e=[]
    for i in (1,2):
        x,y,_=reference(i,V*t)[0]
        e.append(hypot(row[2*i-1]-x+V*t,row[2*i]-y))
    err.extend(e)
    if any(lo+.5<=t<=lo+2.9 for lo in [12,25,38,51]):peak.extend(e)
    if any(lo<=t<lo+.01 for lo in [12,25,38,51]):before.append(max(e))
 assert len(rows)>=5390
 print(arg,'cm before | final half | full mean peak holdpeak | gap m',*[round(100*z,3) for z in before+residual(rows)+[statistics.mean(err),max(err),max(peak)]],round(min(r[1] for r in raw),4))
