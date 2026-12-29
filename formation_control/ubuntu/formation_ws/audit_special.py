"""Score dedicated stress and assembly experiments from independent truth."""
import csv,sys,math,statistics
from pathlib import Path
from formation_core import Pose, target, TRIANGLE, wrap
root=Path(sys.argv[1]); mode=sys.argv[2]
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
o=read("formation.csv"); g=read("truth.csv")
if not o or not g: raise SystemExit("missing samples")
t0=float(o[0]["stamp"])-float(o[0]["t"]); end=float(o[-1]["stamp"])
active=[r for r in g if t0<=float(r["stamp"])<=end]
if not active:raise SystemExit("missing synchronized truth")
radius=math.hypot(.25,.2075); d=min(float(r["min_separation"]) for r in active)
scaled=[r for r in o if float(r["guard_scale"])<1.]
done="done t=" in (root/"controller.log").read_text()
print("mode",mode,"completed",done,"duration",round(float(o[-1]["t"]),2),"truth samples",len(active))
print("min center",round(d,3),"circle clearance",round(d-2*radius,3),"guard scaled samples",len(scaled),"fully stopped samples",sum(float(r["guard_scale"])==0 for r in o))
if scaled:print("first scaling t",round(float(scaled[0]["t"]),2),"last scaling t",round(float(scaled[-1]["t"]),2))
def scores(r):
    p=[Pose(*(float(r[f"car{i}_{v}"]) for v in ("x","y","yaw"))) for i in (1,2,3)]
    q=[target(p[0],off) for off in TRIANGLE]
    return [math.hypot(a.x-b.x,a.y-b.y) for a,b in zip(p[1:],q)],[math.degrees(abs(wrap(a.yaw-b.yaw))) for a,b in zip(p[1:],q)]
if mode=="assembly":
    for name,r in (("first",active[0]),("final",active[-1])):
        print(name,"slot error m",*[round(e,3) for e in scores(r)[0]],"heading deg",*[round(e,2) for e in scores(r)[1]])
    final=[scores(r)[0] for r in active if float(r["stamp"])>=end-3]
    print("last 3s mean slot error",*[round(statistics.mean(e[i] for e in final),3) for i in (0,1)])
    print("initial true xy",*[round(float(active[0][f"car{i}_{v}"]),3) for i in (1,2,3) for v in ("x","y")])
print("No contact event audit; sample-based conservative clearance only.")
