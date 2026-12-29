"""Collect real ROS LaserScan data in a stationary Gazebo scene."""
import argparse,csv,math,time,statistics
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
class Probe(Node):
    def __init__(self,out):
        super().__init__("formation_lidar_probe")
        self.count=[0]*3; self.ranges=[[] for _ in range(3)]
        self.file=open(out,"w",newline="");self.csv=csv.writer(self.file)
        self.csv.writerow(["robot","stamp","angle_rad","range_m"])
        self.subs=[self.create_subscription(LaserScan,f"/car{i+1}/scan",lambda m,i=i:self.scan(i,m),qos_profile_sensor_data) for i in range(3)]
    def scan(self,i,m):
        self.count[i]+=1
        points=[]
        t=m.header.stamp.sec+m.header.stamp.nanosec*1e-9
        for j,r in enumerate(m.ranges):
            a=m.angle_min+j*m.angle_increment
            if math.isfinite(r) and m.range_min<=r<=m.range_max:
                points.append((a,r))
                self.csv.writerow((i+1,t,a,r))
        self.file.flush()
        if points:self.ranges[i].append(min(r for a,r in points))
        if self.count[i]==1:print(f"car{i+1}: {len(m.ranges)} beams, angle [{m.angle_min:.3f},{m.angle_max:.3f}], {len(points)} finite returns",flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--log",required=True);a=ap.parse_args()
    rclpy.init();n=Probe(a.log);end=time.monotonic()+25
    try:
        while time.monotonic()<end and min(n.count)<25:rclpy.spin_once(n,timeout_sec=.2)
        ok=min(n.count)>=25 and all(n.ranges)
        for i in range(3):
            print(f"car{i+1}: frames={n.count[i]}, obstacle range median={statistics.median(n.ranges[i]):.3f}m" if n.ranges[i] else f"car{i+1}: frames={n.count[i]} no finite return",flush=True)
        if n.ranges[0]:
            r=statistics.median(n.ranges[0]);print(f"leader expected 2.60m, measured {r:.3f}m",flush=True);ok=ok and abs(r-2.6)<.08
        print("LIDAR_PROBE_PASS",bool(ok),flush=True)
    finally:n.file.close();n.destroy_node();rclpy.shutdown()
    raise SystemExit(0 if ok else 1)
if __name__=="__main__":main()
