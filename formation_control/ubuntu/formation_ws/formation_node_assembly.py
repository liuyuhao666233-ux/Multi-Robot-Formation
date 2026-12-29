"""ROS2 V3: wheel+IMU prediction, simulated NavSat position updates, no world pose feedback."""
import argparse,csv,math,time,random,os
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, NavSatFix
from formation_v2 import *

def stamp(m):return m.header.stamp.sec+m.header.stamp.nanosec*1e-9
def yaw(q):return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
class Formation(Node):
    def __init__(self,log):
        super().__init__("formation_assembly")
        self.pubs=[self.create_publisher(Twist,f"/car{i}/cmd_vel",10) for i in (1,2,3)]
        self.subs=[]
        for i in range(3):
            self.subs.append(self.create_subscription(Odometry,f"/car{i+1}/odom",lambda m,i=i:self.odom(i,m),10))
            self.subs.append(self.create_subscription(Imu,f"/car{i+1}/imu",lambda m,i=i:self.imu(i,m),10))
            self.subs.append(self.create_subscription(NavSatFix,f"/car{i+1}/fix",lambda m,i=i:self.fix(i,m),10))
        self.fix_t=[-1.]*3; self.fix_wall=[0.]*3; self.xy=[None]*3; self.rng=[random.Random(300+i+100*int(os.getenv("FORMATION_SEED","0"))) for i in range(3)]
        self.mode="assembly"; self.hold_since=None
        self.poses=[None]*3; self.prev=[None]*3; self.imu0=[None]*3; self.head=[None]*3
        self.ow=[0.]*3; self.iw=[0.]*3; self.ot=[-1.]*3; self.it=[-1.]*3; self.omega=[0.]*3
        self.started=time.monotonic(); self.t0=None; self.last_phase=None; self.done=False; self.failed=False
        self.file=open(log,'w',newline=''); self.csv=csv.writer(self.file)
        self.csv.writerow(["t","stamp","phase","min_separation","follower1_error","follower2_error","guard_scale","predicted_min"]+[f"car{i}_{v}" for i in (1,2,3) for v in ("x","y","yaw","v","w")])
        self.timer=self.create_timer(.05,self.step)
    def imu(self,i,m):
        t=stamp(m); h=yaw(m.orientation); w=m.angular_velocity.z
        if t<=self.it[i] or not all(math.isfinite(x) for x in (h,w)):return
        if self.imu0[i] is None:self.imu0[i]=h
        self.head[i]=wrap(SPAWNS[i].yaw+h-self.imu0[i])
        self.omega[i]=w; self.it[i]=t; self.iw[i]=time.monotonic()
    def fix(self,i,m):
        t=stamp(m)
        if t<=self.fix_t[i] or m.status.status<0 or not all(math.isfinite(z) for z in (m.latitude,m.longitude)):return
        # WGS84 local tangent plane at 0N,0E; simulation area is <80m.
        x=math.radians(m.longitude)*6378137.0
        y=math.radians(m.latitude)*6335439.327
        if self.xy[i] is None:
            self.get_logger().info(f"car{i+1} first fix: {x:.3f},{y:.3f}")
        # Explicit seeded measurement-noise model; the sensor itself is idealized.
        x+=self.rng[i].gauss(0,.03);y+=self.rng[i].gauss(0,.03)
        self.xy[i]=(x,y);self.fix_t[i]=t;self.fix_wall[i]=time.monotonic()
        if self.poses[i] is not None:
            p=self.poses[i]
            self.poses[i]=Pose(p.x+.35*(x-p.x),p.y+.35*(y-p.y),p.yaw)
    def odom(self,i,m):
        if self.head[i] is None or self.xy[i] is None:return
        t=stamp(m); p=m.pose.pose.position; h=yaw(m.pose.pose.orientation)
        if t<=self.ot[i] or not all(math.isfinite(x) for x in (p.x,p.y,h)):return
        raw=Pose(p.x,p.y,h); prev=self.prev[i]; newh=self.head[i]
        if prev is None:self.poses[i]=Pose(*self.xy[i],newh)
        else:
            cur=self.poses[i]; dh=wrap(h-prev.yaw); a=prev.yaw+dh/2
            d=(raw.x-prev.x)*math.cos(a)+(raw.y-prev.y)*math.sin(a)
            mid=cur.yaw+wrap(newh-cur.yaw)/2
            self.poses[i]=Pose(cur.x+d*math.cos(mid),cur.y+d*math.sin(mid),newh)
        self.prev[i]=raw; self.ot[i]=t; self.ow[i]=time.monotonic()
    def send(self,cs):
        for p,(v,w) in zip(self.pubs,cs):
            m=Twist();m.linear.x=float(v);m.angular.z=float(w);p.publish(m)
    def stop(self):self.send([(0.,0.)]*3)
    def fail(self,msg):
        self.get_logger().error(msg);self.stop();self.done=True;self.failed=True
    def step(self):
        if self.done:return
        now=time.monotonic()
        if any(p is None for p in self.poses) or any(now-x>.65 for x in self.ow+self.iw+self.fix_wall) or max(self.ot)-min(self.ot)>.25 or any(abs(a-b)>.25 for a,b in zip(self.ot,self.it)):
            self.stop()
            if self.t0 is not None or now-self.started>20:self.fail("Odometry, IMU or NavSat missing/stale")
            return
        if self.t0 is None:self.t0=self.ot[0]
        t=self.ot[0]-self.t0; ps=self.poses
        if t<0 or now-self.started>240:self.fail("Clock watchdog");return
        d=separation(ps)
        if d<GUARD:self.fail(f"Estimated separation guard {d:.3f}");return
        phase,v,w,off,rates=schedule(t)
        phase="assembly"; v=w=0.; off=TRIANGLE; rates=ZERO
        if phase!=self.last_phase:self.get_logger().info(f"{phase} t={t:.2f}");self.last_phase=phase
        if phase=="done":self.stop();self.done=True;return
        cs=[(v,w)]+[follow(ps[0],p,o,r,v,self.omega[0]) for p,o,r in zip(ps[1:],off,rates)]
        # Empty arena with left/right initial zones. Leader stays parked.
        # Target slots derive from measured leader position and orientation.
        goals=[target(ps[0],o) for o in TRIANGLE]
        cs=[(0.,0.)]; settled=True
        for p,g in zip(ps[1:],goals):
            d_goal=math.hypot(g.x-p.x,g.y-p.y)
            e_yaw=wrap(g.yaw-p.yaw)
            if d_goal>.06:
                heading=math.atan2(g.y-p.y,g.x-p.x)
                e=wrap(heading-p.yaw)
                cs.append((min(.30,.7*d_goal)*max(0.,math.cos(e)),clamp(2.2*e,-1.,1.)))
            elif abs(e_yaw)>.08:
                cs.append((0.,clamp(1.8*e_yaw,-.8,.8)))
            else:cs.append((0.,0.))
            if d_goal>.085 or abs(e_yaw)>.12:settled=False
        if settled:
            if self.hold_since is None:self.hold_since=t
            if t-self.hold_since>=3:
                self.get_logger().info(f"done t={t:.2f}");self.stop();self.done=True;return
        else:self.hold_since=None
        if t>45:self.fail("Assembly timeout");return
        cs,scale,pred=guard(ps,cs);self.send(cs)
        es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps[1:],[target(ps[0],o) for o in off])]
        self.csv.writerow([t,self.ot[0],phase,d,*es,scale,pred]+[z for p,c in zip(ps,cs) for z in (p.x,p.y,p.yaw,*c)]);self.file.flush()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--log",required=True);a=ap.parse_args()
    rclpy.init();n=Formation(a.log)
    try:
        while rclpy.ok() and not n.done:rclpy.spin_once(n,timeout_sec=.1)
    except KeyboardInterrupt:pass
    finally:
        for _ in range(6):n.stop();time.sleep(.05)
        n.file.close();bad=n.failed or not n.done;n.destroy_node();rclpy.shutdown()
    raise SystemExit(int(bad))
if __name__=="__main__":main()
