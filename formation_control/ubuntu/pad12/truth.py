"""Independent Gazebo truth logger; no feedback to controller."""
import csv, json, math, signal, subprocess, sys

proc=subprocess.Popen(["ign","topic","-e","-t","/world/convoy/dynamic_pose/info","--json-output"],stdout=subprocess.PIPE,text=True)
signal.signal(signal.SIGTERM,lambda *_:proc.terminate())
prev=-1.
try:
    with open(sys.argv[1],"w",buffering=1,newline="") as f:
        w=csv.writer(f)
        w.writerow(["stamp","min_separation"]+[f"car{i}_{v}" for i in range(1,6) for v in ("x","y","yaw")])
        for line in proc.stdout:
            if not line.startswith("{"): continue
            try:
                msg=json.loads(line)
                stamp=msg.get("header",{}).get("stamp",{})
                t=int(stamp.get("sec",0))+int(stamp.get("nsec",0))*1e-9
                if t < prev+.019: continue
                poses={}
                for p in msg.get("pose",[]):
                    name=p.get("name")
                    if name not in ("car1","car2","car3","car4","car5"): continue
                    pos=p.get("position",{}); q=p.get("orientation",{})
                    yaw=math.atan2(2*(q.get("w",0)*q.get("z",0)+q.get("x",0)*q.get("y",0)),1-2*(q.get("y",0)**2+q.get("z",0)**2))
                    poses[name]=(pos.get("x",0),pos.get("y",0),yaw)
                if len(poses)!=5: continue
                ps=[poses[f"car{i}"] for i in range(1,6)]
                d=min(math.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(ps) for b in ps[i+1:])
                w.writerow([t,d]+[z for p in ps for z in p]); prev=t
            except (ValueError,TypeError,KeyError): continue
finally:
    proc.terminate(); proc.wait()
