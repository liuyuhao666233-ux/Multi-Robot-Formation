"""Report V2 timing, pose accuracy, and conservative acceptance metrics."""
import csv, math, statistics, bisect, sys
from pathlib import Path
from formation_v2 import *
root=Path(sys.argv[1])
def read(n):
    with (root/n).open() as f:return list(csv.DictReader(f))
o=read("formation.csv");g=read("truth.csv")
if not o or not g:raise SystemExit("Missing data")
ts=[float(r["stamp"]) for r in g]
t0=float(o[0]["stamp"])-float(o[0]["t"]);end=float(o[-1]["stamp"])
active=[r for r in g if t0<=float(r["stamp"])<=end]
ats=[float(r["stamp"]) for r in active]
print("truth rate %.2f Hz; maximum gap %.3f s"%((len(ats)-1)/(ats[-1]-ats[0]),max(b-a for a,b in zip(ats,ats[1:]))))
def truth_at(t,i):
    j=bisect.bisect_right(ts,t)
    if not 0<j<len(ts) or ts[j]-ts[j-1]>.15:return None
    z=(t-ts[j-1])/(ts[j]-ts[j-1])
    a,b=([float(g[k][f"car{i}_{v}"]) for v in ("x","y","yaw")] for k in (j-1,j))
    return (a[0]+z*(b[0]-a[0]),a[1]+z*(b[1]-a[1]),wrap(a[2]+z*wrap(b[2]-a[2])))
for i in (1,2,3):
    e=[];h=[]
    for r in o:
        t=float(r["stamp"]);p=truth_at(t,i)
        if p is None:continue
        x,y,a=[float(r[f"car{i}_{v}"]) for v in ("x","y","yaw")]
        e.append(math.hypot(x-p[0],y-p[1]));h.append(math.degrees(abs(wrap(a-p[2]))))
    print(f"car{i}: pose RMSE {math.sqrt(statistics.mean(x*x for x in e)):.3f}m, max {max(e):.3f}m, heading mean {statistics.mean(h):.2f}deg, max {max(h):.2f}deg")
r=min(active,key=lambda x:float(x["min_separation"]))
print("closest sample at %.2fs, center %.3fm, circle clearance %.3fm"%(float(r["stamp"])-t0,float(r["min_separation"]),float(r["min_separation"])-2*math.hypot(.25,.2075)))
print("Contact events not measured; no claim of certified collision safety.")
