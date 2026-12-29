"""Estimate a single yaw-slip gain from leader turn only, evaluate held-out replay.
Offline analysis; not a real localization system.
"""
import bisect,csv,math,statistics,sys
from pathlib import Path
root=Path(sys.argv[1])
def read(n):
    with (root/n).open() as f: return list(csv.DictReader(f))
def wrap(a): return math.atan2(math.sin(a),math.cos(a))
o=read("formation.csv"); g=read("truth.csv"); ts=[float(r["stamp"]) for r in g]
def gt(t,i):
    j=bisect.bisect_right(ts,t)
    if j<1 or j>=len(ts) or ts[j]-ts[j-1]>.35:return None
    q=(t-ts[j-1])/(ts[j]-ts[j-1])
    a,b=([float(g[k][f"car{i}_{v}"]) for v in ("x","y","yaw")] for k in (j-1,j))
    return a[0]+q*(b[0]-a[0]),a[1]+q*(b[1]-a[1]),wrap(a[2]+q*wrap(b[2]-a[2]))
def od(r,i):return tuple(float(r[f"car{i}_{v}"]) for v in ("x","y","yaw"))
cal=[r for r in o if r["phase"]=="triangle_turn" and gt(float(r["stamp"]),1)]
a,b=cal[0],cal[-1]
yaw_true=wrap(gt(float(b["stamp"]),1)[2]-gt(float(a["stamp"]),1)[2])
yaw_odom=wrap(od(b,1)[2]-od(a,1)[2])
gain=yaw_true/yaw_odom
print(f"Training only car1 turn: odom yaw {yaw_odom:.4f}rad; truth {yaw_true:.4f}rad; yaw gain {gain:.4f}; effective wheel separation multiplier {1/gain:.3f}")
for i in (1,2,3):
    prev=od(o[0],i); x,y,h=prev
    errors=[]; after=[]
    for r in o[1:]:
        p=od(r,i); dh=wrap(p[2]-prev[2]); mid=prev[2]+dh/2
        d=(p[0]-prev[0])*math.cos(mid)+(p[1]-prev[1])*math.sin(mid)
        corrected=gain*dh
        x+=d*math.cos(h+corrected/2);y+=d*math.sin(h+corrected/2);h=wrap(h+corrected)
        prev=p
        t=float(r["stamp"]); truth=gt(t,i)
        if not truth or (i==1 and r["phase"]=="triangle_turn"):continue
        row=(math.hypot(p[0]-truth[0],p[1]-truth[1]),math.hypot(x-truth[0],y-truth[1]))
        errors.append(row)
        if float(r["t"])>=20: after.append(row)
    for label,items in (("held-out",errors),("post-turn",after)):
        print(f"car{i} {label}: mean position error raw={statistics.mean(v[0] for v in items):.3f}m calibrated={statistics.mean(v[1] for v in items):.3f}m; max raw={max(v[0] for v in items):.3f}m calibrated={max(v[1] for v in items):.3f}m")
