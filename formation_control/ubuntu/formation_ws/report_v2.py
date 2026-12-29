"""V2 metrics: true pose scoring, no truth in controller."""
import csv,math,statistics,sys
from pathlib import Path
from formation_v2 import *
run=Path(sys.argv[1])
def read(n):
    with (run/n).open() as f:return list(csv.DictReader(f))
o=read("formation.csv");g=read("truth.csv")
if not o:raise SystemExit("No controller rows")
t0=float(o[0]["stamp"])-float(o[0]["t"]);end=float(o[-1]["stamp"])
es={}; distances=[]; total=[]; final={}
for r in g:
    t=float(r["stamp"])
    if not t0<=t<=end:continue
    phase,_,_,off,_=schedule(t-t0)
    ps=[Pose(*[float(r[f"car{i}_{a}"]) for a in ("x","y","yaw")]) for i in (1,2,3)]
    vals=[math.hypot(p.x-q.x,p.y-q.y) for p,q in zip(ps[1:],[target(ps[0],o) for o in off])]
    es.setdefault(phase,[]).extend(vals);total.extend(vals);distances.append(float(r["min_separation"]))
    if (phase=="column" and t-t0>=51) or (phase=="line" and t-t0>=97):final.setdefault(phase,[]).append(vals)
print("done", "done t=" in (run/"controller.log").read_text(),"last controller t",o[-1]["t"],"truth samples",len(distances))
print("overall mean/max",round(statistics.mean(total),3),round(max(total),3),"minimum center",round(min(distances),3),"circle clearance",round(min(distances)-2*math.hypot(.25,.2075),3))
print("guard scaled samples",sum(float(r["guard_scale"])<1 for r in o))
for phase,e in es.items():print(phase,"mean/max",round(statistics.mean(e),3),round(max(e),3))
for phase,e in final.items():print(phase,"final 3s mean by follower",*[round(statistics.mean(x[i] for x in e),3) for i in range(2)])
