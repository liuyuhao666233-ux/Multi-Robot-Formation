"""Three-car scan-based detour, column traversal, then formation restoration."""
import argparse,csv,time,math
import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from formation_node_v3 import Formation,stamp
from formation_core import Pose,target,TRIANGLE,wrap,rotate,separation
from formation_v2 import guard
from convoy_core import *
from shared_grid_full import FullGrid,plan
from pathlib import Path
class Convoy(Formation):
    def __init__(self,log):
        super().__init__(log)
        self.scan_t=[-1.]*3;self.scan_wall=[0.]*3;self.points=[None]*3
        for i in range(3):
            self.subs.append(self.create_subscription(LaserScan,f"/car{i+1}/scan",lambda m,i=i:self.scan(i,m),qos_profile_sensor_data))
        self.grid=FullGrid();self.beams=[None]*3;self.last_map=-1.;self.map_path=Path(log).with_name("shared_map.json");self.formation_choice=None
        self.state="plan";self.origin=None;self.route=None;self.s=0.;self.last_t=None;self.hold=None
        self.file.close();self.file=open(log,'w',newline='');self.csv=csv.writer(self.file)
        self.csv.writerow(["t","stamp","phase","min_separation","progress","guard_scale","scan_stop","error1","error2","error3"]+[f"car{i}_{v}" for i in (1,2,3) for v in ("x","y","yaw","v","w")])
    def scan(self,i,m):
        t=stamp(m)
        if t<=self.scan_t[i] or not m.ranges:return
        pts=[];beams=[]
        for j,r in enumerate(m.ranges):
            a=m.angle_min+j*m.angle_increment
            if math.isfinite(r) and m.range_min<=r<=m.range_max:
                pt=(r*math.cos(a),r*math.sin(a));pts.append(pt);beams.append((*pt,True))
            elif r==float("inf") or (math.isfinite(r) and r>m.range_max):
                beams.append((m.range_max*math.cos(a),m.range_max*math.sin(a),False))
        self.beams[i]=beams
        self.points[i]=pts;self.scan_t[i]=t;self.scan_wall[i]=time.monotonic()
    def change(self,state,t):
        self.state=state;self.hold=None
        self.get_logger().info(f"{state} t={t:.2f}")
    def step(self):
        if self.done:return
        now=time.monotonic()
        stale=(any(p is None for p in self.poses+self.points) or any(now-x>.65 for x in self.ow+self.iw+self.fix_wall+self.scan_wall) or max(self.ot)-min(self.ot)>.25 or any(abs(a-b)>.25 for a,b in zip(self.ot,self.it)) or any(abs(a-b)>.35 for a,b in zip(self.ot,self.scan_t)))
        if stale:
            self.stop()
            if self.t0 is not None or now-self.started>25:self.fail("Missing/stale sensor stream")
            return
        if self.t0 is None:self.t0=self.ot[0]
        t=self.ot[0]-self.t0;ps=self.poses
        dt=0 if self.last_t is None else max(0,min(.10,t-self.last_t));self.last_t=t
        d=separation(ps)
        if d<.90:self.fail(f"Estimated separation guard {d:.3f}");return
        if t>180 or now-self.started>300:self.fail("Convoy timeout");return
        if t-self.last_map>=.5:
            for i in range(3):self.grid.observe_beams(ps[i],self.beams[i],i+1)
            self.last_map=t
            if self.state!="plan":self.grid.save(self.map_path.with_name("shared_map_latest.json"))
        if self.state=="plan":
            self.stop()
            if t<.8:return
            self.origin=ps[0]
            try:self.route,self.formation_choice,blocked=plan(self.grid,self.origin)
            except ValueError as e:self.fail(str(e));return
            self.grid.save(self.map_path)
            import json
            self.map_path.with_name("route.json").write_text(json.dumps(dict(points=self.route.points,formation=self.formation_choice,blocked=sorted(blocked),length=self.route.length)))
            self.get_logger().info(f"shared grid hits={len(self.grid.hits)}, free={len(self.grid.free)}, sources={sorted(self.grid.sources)}, formation={self.formation_choice}, route length={self.route.length:.3f}m")
            self.change("triangle_travel" if self.formation_choice=="triangle" else "rear_back",t)
        g0=self.origin
        front=target(g0,(-GAP,0.));rear=target(g0,(-2*GAP,0.))
        rear_side=target(g0,(-2*GAP,-.85))
        tri1=target(g0,TRIANGLE[0]);tri2=target(g0,TRIANGLE[1])
        speed=0.
        if self.state=="rear_back":gs=[g0,tri1,rear_side]
        elif self.state=="front_center":gs=[g0,front,rear_side]
        elif self.state=="rear_center":gs=[g0,front,rear]
        elif self.state=="triangle_travel":
            ref=self.route.at(self.s)
            gs=[ref]+[target(ref,o) for o in TRIANGLE]
            if max(math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs))<.18 and self.s<self.route.length:
                self.s=min(self.route.length,self.s+.28*dt);speed=.28 if self.s<self.route.length else 0.
            ref=self.route.at(self.s);gs=[ref]+[target(ref,o) for o in TRIANGLE]
        elif self.state=="convoy":
            gs=[self.route.at(self.s-i*GAP) for i in range(3)]
            es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs)]
            if max(es)<.18 and self.s<self.route.length:
                self.s=min(self.route.length,self.s+.25*dt);speed=.25 if self.s<self.route.length else 0.
            gs=[self.route.at(self.s-i*GAP) for i in range(3)]
        else:
            end=self.route.at(self.route.length)
            if self.state=="restore_front":gs=[end,target(end,TRIANGLE[0]),self.route.at(self.route.length-2*GAP)]
            else:gs=[end,target(end,TRIANGLE[0]),target(end,TRIANGLE[1])]
        es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs)]
        if self.state in ("convoy","triangle_travel") and self.s<self.route.length:
            cs=[tracking(p,g,speed) for p,g in zip(ps,gs)]
        else:cs=[goto(p,g) for p,g in zip(ps,gs)]
        # Keep nonmoving cars fixed during each assembly stage.
        if self.state in ("rear_back","front_center","rear_center","restore_front","restore_rear"):
            moving=1 if self.state in ("front_center","restore_front") else 2
            cs=[c if i==moving else (0.,0.) for i,c in enumerate(cs)]
            ready=es[moving]<.11 and abs(wrap(ps[moving].yaw-gs[moving].yaw))<.14
        else:ready=self.s>=self.route.length and max(es)<.11 and all(abs(wrap(p.yaw-g.yaw))<.15 for p,g in zip(ps,gs))
        if ready:
            if self.hold is None:self.hold=t
            if t-self.hold>=1.:
                next_state={"rear_back":"front_center","front_center":"rear_center","rear_center":"convoy","triangle_travel":"done","convoy":"restore_front","restore_front":"restore_rear","restore_rear":"done"}[self.state]
                if next_state=="done":self.grid.save(self.map_path.with_name("shared_map_latest.json"));self.change("done",t);self.stop();self.done=True;return
                self.change(next_state,t);self.stop();return
        else:self.hold=None
        cs,scale,pred=guard(ps,cs)
        blocked=any(obstacle_guard(p,c,pts) for p,c,pts in zip(ps,cs,self.points))
        if blocked:cs=[(0.,0.)]*3
        self.send(cs)
        self.csv.writerow([t,self.ot[0],self.state,d,self.s,scale,int(blocked),*es]+[z for p,c in zip(ps,cs) for z in (p.x,p.y,p.yaw,*c)]);self.file.flush()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--log",required=True);a=ap.parse_args()
    rclpy.init();n=Convoy(a.log)
    try:
        while rclpy.ok() and not n.done:rclpy.spin_once(n,timeout_sec=.1)
    except KeyboardInterrupt:pass
    finally:
        for _ in range(6):n.stop();time.sleep(.05)
        n.file.close();bad=n.failed or not n.done;n.destroy_node();rclpy.shutdown()
    raise SystemExit(int(bad))
if __name__=="__main__":main()
