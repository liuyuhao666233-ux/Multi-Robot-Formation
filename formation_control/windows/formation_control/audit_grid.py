"""Truth-only sampled geometry audit; obstacle coordinates used for scoring, not planning."""
import csv,math,statistics,sys,json
from pathlib import Path
from formation_core import Pose,target,TRIANGLE,wrap
root=Path(sys.argv[1]);scene=sys.argv[2]
def read(n):
    with (root/n).open() as f:return list(csv.DictReader(f))
o=read("formation.csv");g=read("truth.csv")
if not o or not g:raise SystemExit("Missing data")
t0=float(o[0]["stamp"])-float(o[0]["t"]);end=float(o[-1]["stamp"])
active=[r for r in g if t0<=float(r["stamp"])<=end]
if not active:raise SystemExit("Missing synchronized truth")
radius=math.hypot(.25,.2075)
def poses(r):return [Pose(*(float(r[f"car{i}_{v}"]) for v in ("x","y","yaw"))) for i in (1,2,3)]
def clearance(p):
    if scene=="multi":return min(math.hypot(p.x-x,p.y-y)-.38-radius for x,y in ((2.7,0),(4.8,1.3)))
    if scene=="corridor":return min(math.hypot(max(abs(p.x-4.1)-1.8,0),max(abs(p.y-y)-.12,0))-radius for y in (1.17,-1.17))
    return float("inf")
d=min(float(r["min_separation"]) for r in active)
c=min(clearance(p) for r in active for p in poses(r))
ps=poses(active[-1]);errors=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps[1:],[target(ps[0],o) for o in TRIANGLE])]
m=json.loads((root/"shared_map.json").read_text());route=json.loads((root/"route.json").read_text())
print("scene",scene,"completed","done t=" in (root/"controller.log").read_text(),"last phase",o[-1]["phase"],"duration",round(float(o[-1]["t"]),2))
print("map occupied cells",len(m["hits"]),"free cells",len(m["free"]),"sources",m["sources"],"chosen formation",route["formation"],"route length",round(route["length"],3))
print("min center",round(d,3),"inter-car circle clearance",round(d-2*radius,3),"obstacle clearance",round(c,3) if math.isfinite(c) else "N/A")
print("final x",*[round(p.x,3) for p in ps],"triangle error",*[round(e,3) for e in errors],"heading error deg",*[round(math.degrees(abs(wrap(p.yaw-ps[0].yaw))),2) for p in ps[1:]])
print("scan stops",sum(int(r["scan_stop"]) for r in o),"separation interventions",sum(float(r["guard_scale"])<1 for r in o),"truth samples",len(active))
for phase in dict.fromkeys(r["phase"] for r in o):
    v=[r for r in o if r["phase"]==phase]
    print(phase,round(float(v[0]["t"]),2),round(float(v[-1]["t"]),2),"max estimated tracking error",round(max(float(r[f"error{i}"]) for r in v for i in (1,2,3)),3))
print("No contact event audit. Planning uses initial map; unknown cells are allowed with penalty. Full-beam variant updates map without replanning.")
