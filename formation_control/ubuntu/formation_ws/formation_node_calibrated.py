"""ROS 2 formation demo. Calibrated wheel odometry. No Gazebo ground truth in controller."""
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
    def __init__(self, log):
        super().__init__("formation_controller")
        self.pubs = [self.create_publisher(Twist,f"/car{i}/cmd_vel",10) for i in range(1,4)]
        self.subs = [self.create_subscription(Odometry,f"/car{i+1}/odom",lambda m,i=i:self.on_odom(i,m),10) for i in range(3)]
        self.raw=[None]*3
        self.prev_odom=[None]*3
        self.yaw_gain=0.6543 # trained on run.rYKXSg car1 triangle_turn only
        self.initial=[None]*3
        self.last=[0.]*3
        self.stamps=[0.]*3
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
        t=stamp(m)
        prev=self.prev_odom[i]
        if prev is None:
            self.raw[i]=SPAWNS[i]
            self.initial[i]=SPAWNS[i]
        elif t<=self.stamps[i]:
            return
        else:
            dh=wrap(pose.yaw-prev.yaw)
            mid=prev.yaw+dh/2
            d=(pose.x-prev.x)*math.cos(mid)+(pose.y-prev.y)*math.sin(mid)
            current=self.raw[i]
            corrected=self.yaw_gain*dh
            self.raw[i]=Pose(current.x+d*math.cos(current.yaw+corrected/2),
                             current.y+d*math.sin(current.yaw+corrected/2),
                             wrap(current.yaw+corrected))
        self.prev_odom[i]=pose
        self.last[i]=time.monotonic()
        self.stamps[i]=t

    def command(self,commands):
        for pub,(v,w) in zip(self.pubs,commands):
            m=Twist(); m.linear.x=float(v); m.angular.z=float(w); pub.publish(m)

    def stop(self):
        self.command([(0,0)]*3)

    def fail(self,reason):
        self.get_logger().error(reason)
        self.stop(); self.failed=True; self.done=True

    def step(self):
        if self.done: return
        now=time.monotonic()
        if any(x is None for x in self.raw) or any(now-x>.65 for x in self.last):
            self.stop()
            if self.t0 is not None or now-self.start_wall>20:
                self.fail("Odometry missing or stale")
            return
        if max(self.stamps)-min(self.stamps)>.25:
            self.stop()
            if now-self.start_wall>20: self.fail("Odometry stamps inconsistent")
            return
        if self.t0 is None:
            self.t0=self.stamps[0]
        t=self.stamps[0]-self.t0
        if t<0 or now-self.start_wall>220:
            self.fail("Time reset or watchdog"); return
        poses=[relative_to_world(r,b,s) for r,b,s in zip(self.raw,self.initial,SPAWNS)]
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
        self.csv.writerow([t,self.stamps[0],phase,d,*errors]+[z for p,c in zip(poses,commands) for z in (p.x,p.y,p.yaw,*c)])
        self.file.flush()

def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--log",default="formation.csv"); a=parser.parse_args()
    rclpy.init(); node=Formation(a.log)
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
