"""Compare the three experiments by simulation ground-truth formation error."""
import csv,math,statistics,sys
from pathlib import Path
from formation_core import Pose,schedule,target
root=Path(__file__).resolve().parent
labels={"raw_odometry":"latest","truth_feedback":"latest_truth","calibrated_odometry":"latest_calibrated"}
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
for label,ptr in labels.items():
    run=Path((root/ptr).read_text().strip())
    rows=read(run/"formation.csv"); truth=read(run/"truth.csv")
    if not rows: print(label,"no controller rows");continue
    t0=float(rows[0]["stamp"])-float(rows[0]["t"])
    end=float(rows[-1]["stamp"])
    phase_errors={}; min_sep=float("inf")
    for r in truth:
        t=float(r["stamp"])
        if not t0<=t<=end:continue
        ps=[Pose(*[float(r[f"car{i}_{v}"]) for v in ("x","y","yaw")]) for i in (1,2,3)]
        phase,_,_,off,_=schedule(t-t0)
        min_sep=min(min_sep,float(r["min_separation"]))
        phase_errors.setdefault(phase,[]).extend(math.hypot(p.x-q.x,p.y-q.y) for p,q in zip(ps[1:],[target(ps[0],o) for o in off]))
    done="done t=" in (run/"controller.log").read_text()
    print(label,run.name,"completed="+str(done),"min separation=%.3fm"%min_sep)
    all_errors=[e for es in phase_errors.values() for e in es]
    if all_errors:print(" overall mean %.3fm max %.3fm"%(statistics.mean(all_errors),max(all_errors)))
    for phase,es in phase_errors.items():print(" ",phase,"mean %.3fm max %.3fm"%(statistics.mean(es),max(es)))
