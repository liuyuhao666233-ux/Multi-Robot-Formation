"""Independent truth evaluation for single-cylinder convoy experiment."""
import csv,math,statistics,sys,bisect
from pathlib import Path
from formation_core import Pose,TRIANGLE,target,wrap
run=Path(sys.argv[1])
def read(n):
    with (run/n).open() as f:return list(csv.DictReader(f))
o=read("formation.csv");g=read("truth.csv")
if not o or not g:raise SystemExit("Missing data")
t0=float(o[0]["stamp"])-float(o[0]["t"]);end=float(o[-1]["stamp"])
active=[r for r in g if t0<=float(r["stamp"])<=end]
if not active:raise SystemExit("No synchronized truth")
radius=math.hypot(.25,.2075)
def poses(r):return [Pose(*(float(r[f"car{i}_{v}"]) for v in ("x","y","yaw"))) for i in (1,2,3)]
def slots(ps):return [math.hypot(p.x-q.x,p.y-q.y) for p,q in zip(ps[1:],[target(ps[0],a) for a in TRIANGLE])]
clear=[min(math.hypot(p.x-3,p.y)-.4-radius for p in poses(r)) for r in active]
d=min(float(r["min_separation"]) for r in active)
print("done", "done t=" in (run/"controller.log").read_text(),"last phase",o[-1]["phase"],"duration",round(float(o[-1]["t"]),2),"truth samples",len(active))
print("min inter-car center",round(d,3),"conservative inter-car clearance",round(d-2*radius,3),"min obstacle clearance",round(min(clear),3))
print("scan stops",sum(int(r["scan_stop"]) for r in o),"separation interventions",sum(float(r["guard_scale"])<1 for r in o))
print("final true x",*[round(p.x,3) for p in poses(active[-1])],"final triangle slot errors",*[round(v,3) for v in slots(poses(active[-1]))])
print("final heading errors deg",*[round(math.degrees(abs(wrap(p.yaw-poses(active[-1])[0].yaw))),2) for p in poses(active[-1])[1:]])
print("progress",o[-1]["progress"])
for phase in dict.fromkeys(r["phase"] for r in o):
    v=[r for r in o if r["phase"]==phase]
    print(phase,round(float(v[0]["t"]),2),round(float(v[-1]["t"]),2),"max estimated target error",round(max(float(r[f"error{i}"]) for r in v for i in (1,2,3)),3))
print("Sampled geometry audit only; no contact event count; no certification.")
