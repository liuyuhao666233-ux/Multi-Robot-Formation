"""Summarize controller estimates and independent world-pose audit."""
import csv, math, sys, statistics
from pathlib import Path
from formation_core import Pose, schedule, target

root=Path(sys.argv[1])
def read(name):
    with (root/name).open() as f: return list(csv.DictReader(f))
rows=read("formation.csv")
if not rows: raise SystemExit("No controller rows")
print("Controller: rows",len(rows),"last phase",rows[-1]["phase"],"time",rows[-1]["t"])
print("Odom minimum center distance:",round(min(float(r["min_separation"]) for r in rows),3))
t0=float(rows[0]["stamp"])-float(rows[0]["t"])
truth=read("truth.csv")
active=[r for r in truth if t0<=float(r["stamp"])<=float(rows[-1]["stamp"])]
if not active: raise SystemExit("No synchronized world truth")
print("World truth: samples",len(active),"min center separation",round(min(float(r["min_separation"]) for r in active),3))
errors={}
for r in active:
    t=float(r["stamp"])-t0
    phase,_,_,off,_=schedule(t)
    ps=[Pose(*[float(r[f"car{i}_{v}"]) for v in ("x","y","yaw")]) for i in range(1,4)]
    es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps[1:],[target(ps[0],o) for o in off])]
    errors.setdefault(phase,[]).extend(es)
for phase,es in errors.items():
    print(phase, "mean center error",round(statistics.mean(es),3),"max",round(max(es),3),"m")
print("Leader displacement:",round(math.hypot(float(active[-1]["car1_x"])-float(active[0]["car1_x"]),float(active[-1]["car1_y"])-float(active[0]["car1_y"])),3),"m")
