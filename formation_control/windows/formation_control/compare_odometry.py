"""Compare wheel odometry estimates to Gazebo world poses, interpolated by stamp."""
import bisect, csv, math, statistics, sys
from pathlib import Path
root=Path(sys.argv[1])
def rows(name):
    with (root/name).open() as f: return list(csv.DictReader(f))
o=rows("formation.csv"); g=rows("truth.csv")
ts=[float(r["stamp"]) for r in g]
groups={}
for r in o:
    t=float(r["stamp"]); j=bisect.bisect_right(ts,t)
    if not (0<j<len(ts)) or ts[j]-ts[j-1]>.35: continue
    q=(t-ts[j-1])/(ts[j]-ts[j-1])
    for i in range(1,4):
        def interp(v):
            a,b=(float(g[k][f"car{i}_{v}"]) for k in (j-1,j))
            if v=="yaw": return a+q*math.atan2(math.sin(b-a),math.cos(b-a))
            return a+q*(b-a)
        d=math.hypot(float(r[f"car{i}_x"])-interp("x"),float(r[f"car{i}_y"])-interp("y"))
        h=math.degrees(abs(math.atan2(math.sin(float(r[f"car{i}_yaw"])-interp("yaw")),math.cos(float(r[f"car{i}_yaw"])-interp("yaw")))))
        groups.setdefault((r["phase"],i),[]).append((d,h))
for (phase,i),v in groups.items():
    print(f"{phase:18s} car{i} n={len(v):3d} pos_mean={statistics.mean(x for x,y in v):.3f}m pos_max={max(x for x,y in v):.3f}m yaw_mean={statistics.mean(y for x,y in v):.2f}deg")
