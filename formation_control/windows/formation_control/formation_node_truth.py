"""ROS 2 formation demo. Simulation-only upper-bound baseline: Gazebo world pose feedback."""
import argparse, csv, math, time
from pathlib import Path
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from formation_core import *

def stamp(m):
    return m.header.stamp.sec + m.header.stamp.nanosec*1e-9

class Formation(Node):
    def __init__(self, log, truth_path):
        super().__init__("formation_controller")
        self.pubs = [self.create_publisher(Twist,f"/car{i}/cmd_vel",10) for i in range(1,4)]
        self.subs = [self.create_subscription(Odometry,f"/car{i+1}/odom",lambda m,i=i:self.on_odom(i,m),10) for i in range(3)]
        self.raw=[None]*3
        self.initial=[None]*3
        self.last=[0.]*3
        self.stamps=[0.]*3
        self.truth_path=Path(truth_path)
        self.truth_stamp=None
        self.truth_poses=None
        self.truth_wall=0.0
        self.t0=None
        self.start_wall=time.monotonic()
        self.done=False
        self.failed=False
        self.last_phase=None
        self.file=open(log,'w',newline='',encoding='utf-8')
        self.csv=csv.writer(self.file)
        self.csv.writerow(["t","stamp","phase","min_separation","follower1_error","follower2_error"]+[f"car{i}_{v}" for i in range(1,4) for v in ("x","y","yaw","v","w")])
        self.timer=self.create_timer(.05,self.step)

    def on_odom(self,i,m):
        p=m.pose.pose.position
        q=m.pose.pose.orientation
        yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        pose=Pose(p.x,p.y,yaw)
        if not all(math.isfinite(v) for v in (p.x,p.y,yaw)):
            return
        self.raw[i]=pose
        self.last[i]=time.monotonic()
        self.stamps[i]=stamp(m)
        if self.initial[i] is None: self.initial[i]=pose

    def command(self,commands):
        for pub,(v,w) in zip(self.pubs,commands):
            m=Twist(); m.linear.x=float(v); m.angular.z=float(w); pub.publish(m)

    def stop(self):
        self.command([(0,0)]*3)

    def fail(self,reason):
        self.get_logger().error(reason)
        self.stop(); self.failed=True; self.done=True

    def read_truth(self, now):
        # CSV rows are flushed by the simulation logger. Read only completed records.
        try:
            with self.truth_path.open("rb") as f:
                f.seek(0,2); size=f.tell()
                f.seek(max(0,size-8192))
                data=f.read()
            lines=data.splitlines()
            if not data.endswith(b"\n"): lines=lines[:-1]
            if not lines: return
            vals=lines[-1].decode("ascii").split(",")
            if len(vals)!=11: return
            v=[float(x) for x in vals]
            if not all(math.isfinite(x) for x in v): return
            if self.truth_stamp is not None and v[0]<self.truth_stamp:
                self.fail("Truth timestamp reset"); return
            if self.truth_stamp is None or v[0]>self.truth_stamp:
                self.truth_stamp=v[0]
                self.truth_poses=[Pose(*v[i:i+3]) for i in (2,5,8)]
                self.truth_wall=now
        except (OSError,ValueError,UnicodeError):
            return

    def step(self):
        if self.done: return
        now=time.monotonic()
        self.read_truth(now)
        if self.done: return
        if self.truth_poses is None or now-self.truth_wall>.65:
            self.stop()
            if self.t0 is not None or now-self.start_wall>20:
                self.fail("Simulation truth missing or stale")
            return
        if self.t0 is None:
            self.t0=self.truth_stamp
        t=self.truth_stamp-self.t0
        if t<0 or now-self.start_wall>220:
            self.fail("Time reset or watchdog"); return
        poses=self.truth_poses
        d=separation(poses)
        if d<MIN_SEPARATION:
            self.fail(f"Separation guard: {d:.3f} m"); return
        phase,v,w,offsets,rates=schedule(t)
        if phase!=self.last_phase:
            self.get_logger().info(f"{phase} t={t:.2f}")
            self.last_phase=phase
        if phase=="done":
            self.stop(); self.done=True; return
        commands=[(v,w)]+[follow(poses[0],p,o,r,v,w) for p,o,r in zip(poses[1:],offsets,rates)]
        self.command(commands)
        errors=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(poses[1:],[target(poses[0],o) for o in offsets])]
        self.csv.writerow([t,self.truth_stamp,phase,d,*errors]+[z for p,c in zip(poses,commands) for z in (p.x,p.y,p.yaw,*c)])
        self.file.flush()

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--log",default="formation.csv"); parser.add_argument("--truth-input",required=True); a=parser.parse_args()
    rclpy.init(); node=Formation(a.log,a.truth_input)
    try:
        while rclpy.ok() and not node.done: rclpy.spin_once(node,timeout_sec=.1)
    except KeyboardInterrupt: pass
    finally:
        for _ in range(6):
            node.stop(); time.sleep(.05)
        node.file.close(); failed=node.failed or not node.done
        node.destroy_node(); rclpy.shutdown()
    raise SystemExit(int(failed))

if __name__=="__main__": main()
