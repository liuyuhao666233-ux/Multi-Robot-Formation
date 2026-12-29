"""Retrospective diagnostic, not a full acceptance test."""
import csv, math, statistics
from pathlib import Path
from formation_core import Pose, schedule, target
root=Path(__file__).resolve().parent
radius=math.hypot(.25,.2075)
for label,ptr in (("raw","latest"),("truth_reference","latest_truth"),("calibrated","latest_calibrated")):
    run=Path((root/ptr).read_text().strip())
    def read(n):
        with (run/n).open() as f:return list(csv.DictReader(f))
    odom=read("formation.csv"); truth=read("truth.csv")
    t0=float(odom[0]["stamp"])-float(odom[0]["t"])
    end=float(odom[-1]["stamp"])
    data=[]; sep=[]
    for r in truth:
        t=float(r["stamp"])-t0
        if not 0<=t<=end-t0:continue
        ps=[Pose(*(float(r[f"car{i}_{v}"]) for v in ("x","y","yaw"))) for i in (1,2,3)]
        phase,_,_,off,_=schedule(t)
        err=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps[1:],[target(ps[0],o) for o in off])]
        data.append((t,phase,err))
        sep.append((float(r["min_separation"]),t))
    d,t=min(sep)
    print(f"{label}: sampled min center {d:.3f} m at {t:.2f}s; circle clearance {d-2*radius:.3f} m; 0.20m target: {'PASS' if d-2*radius>=.20 else 'FAIL'}")
    for phase,start,endp in (("triangle_turn",10,20),("to_column",20,32),("to_line",40,54)):
        a=[max(e) for t,p,e in data if p==phase]
        print(f"  {phase} peak {max(a):.3f} m; 0.30m target: {'PASS' if max(a)<=.30 else 'FAIL'}")
    for phase,start,endp in (("column",32,40),("line",54,64)):
        a=[e for t,p,e in data if p==phase and t>=endp-3]
        means=[statistics.mean(e[i] for e in a) for i in range(2)]
        print(f"  {phase} final 3s mean each follower {means[0]:.3f}/{means[1]:.3f}m; 0.10m target: {'PASS' if max(means)<=.10 else 'FAIL'}")
    print("  Full acceptance: NOT ESTABLISHED (single run, ~10Hz truth, no contact audit).")
