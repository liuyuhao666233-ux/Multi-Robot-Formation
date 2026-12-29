from control import *
import rclpy,time,sys
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
i=int(sys.argv[1])
rclpy.init(args=[])
n=rclpy.create_node('local_car_'+str(i))
pub=n.create_publisher(Twist,f'/car{i}/cmd_vel',1)
import os
from paths import driver,end
from sensor_msgs.msg import Imu
from rclpy.qos import qos_profile_sensor_data
from collections import deque
mode="history"
assert mode in ("raw","imu","history")
data={}; heads={}; zero={}; prev={}; trail=deque(maxlen=160)
def imu(j,m):
    q=m.orientation
    a=atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    heads[j]=(a-zero.setdefault(j,a),m.header.stamp.sec+m.header.stamp.nanosec*1e-9)

def update(j,m):
    p=m.pose.pose;q=p.orientation
    raw=(p.position.x,p.position.y,atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z)),m.twist.twist.linear.x,m.header.stamp.sec+m.header.stamp.nanosec*1e-9,time.monotonic())
    if j not in heads or abs(heads[j][1]-raw[4])>.1:return
    if mode=="raw":data[j]=raw;return
    a=heads[j][0]
    if j not in prev:x,y=raw[:2]
    else:
        old=prev[j]; x,y,b=data[j][:3]
        ds=(raw[0]-old[0])*cos(old[2])+(raw[1]-old[1])*sin(old[2])
        mid=b+.5*atan2(sin(a-b),cos(a-b))
        x+=ds*cos(mid);y+=ds*sin(mid)
    prev[j]=raw
    data[j]=(x,y,a,*raw[3:])
ids=[i]
subs=[n.create_subscription(Odometry,f'/car{j}/odom',lambda m,j=j:update(j,m),qos_profile_sensor_data) for j in ids]
subs.extend(n.create_subscription(Imu,f'/car{j}/imu',lambda m,j=j:imu(j,m),qos_profile_sensor_data) for j in ids)
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float64
vpub=n.create_publisher(Float64,f'/car{i}/speed',1)
seen=-1.;vtime=-1.;vel=0.;q=None
def speed_only(m):
    global vel,vtime
    vel=m.data
    vtime=time.monotonic()
def scan(m):
    global seen,q
    if i not in data:return
    pts=[(r,m.angle_min+k*m.angle_increment) for k,r in enumerate(m.ranges) if .12<r<2.1]
    if len(pts)<3:return
    r,a=min(pts)
    # Estimate center from angular span of nearest cylindrical post
    angles=[b for x,b in pts if x-r<.095 and abs(b-a)<.19]
    if len(angles)<3:return
    a=(min(angles)+max(angles))/2
    p=data[i];u=.36+(r+.085)*cos(a);v=(r+.085)*sin(a)
    q=(p[0]+u*cos(p[2])-v*sin(p[2]),p[1]+u*sin(p[2])+v*cos(p[2]),0,vel)
    seen=m.header.stamp.sec+m.header.stamp.nanosec*1e-9
if i>1:
    subs.append(n.create_subscription(LaserScan,f'/car{i}/scan',scan,qos_profile_sensor_data))
    subs.append(n.create_subscription(Float64,f'/car{i-1}/speed',speed_only,qos_profile_sensor_data))
brake=None;stable=None;start=time.monotonic();t0=None;last=-1
try:
    while time.monotonic()-start<180:
        rclpy.spin_once(n,timeout_sec=.05)
        if len(data)<len(ids) or any(time.monotonic()-p[-1]>.4 for p in data.values()):
            pub.publish(Twist())
            stable=None
            if t0 is not None or time.monotonic()-start>15:raise RuntimeError(f'stale streams car{i}: {data} {heads}')
            continue
        p=data[i]
        vpub.publish(Float64(data=float(p[3])))
        if i>1 and (q is None or p[4]-seen>.35 or time.monotonic()-vtime>.35):
            pub.publish(Twist())
            if t0 is not None or time.monotonic()-start>20:raise RuntimeError(f"lost local target car{i}, time={p[4]}, seen={seen}")
            continue
        if t0 is None:
            if stable is None:stable=p[4]
            if p[4]-stable<1 or any(abs(q[4]-p[4])>.12 for q in data.values()):
                pub.publish(Twist())
                continue
            from pathlib import Path
            root=Path(sys.argv[2])
            flag=root/f"ready{i}"
            if not flag.exists():
                tmp=root/f"tmp{i}"
                tmp.write_text(str(p[4]))
                tmp.rename(flag)
            flags=list(root.glob("ready[123]"))
            if len(flags)<3:
                pub.publish(Twist())
                if time.monotonic()-start>18:raise RuntimeError("peer unavailable")
                continue
            go=max(float(f.read_text()) for f in flags)+.5
            if p[4]<go:continue
            t0=go
        t=p[4]-t0
        if t>end+6:break
        if int(t*20+1e-6)==int(last*20+1e-6):continue
        last=t
        d,a,v=observe(p,(*q[:3],vel)) if i>1 else (0,0,0)
        speed,b=driver(t,p) if i==1 else follow(d,a,v)
        if mode=="history" and i>1:

            if not trail or dist(q[:2],trail[-1][:2])>.015:trail.append(q)
            # Aim at an earlier point on the predecessor path.
            for point in reversed(trail):
                if dist(point[:2],q[:2])>=.82:
                    u,alpha,_=observe(p,point)
                    if u>.35 and cos(alpha)>0:b=follow(u,alpha,v)[1]
                    break
        if t>end+4:speed=0.
        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05
        prev_t=t
        speed=p[3]+clip(speed-p[3],.6*dt)
        m=Twist();m.linear.x=float(speed);m.angular.z=speed*tan(b)/L;pub.publish(m)
        print(t,p[4],*p[:4],d,speed,b,seen,sep=',',flush=True)
    else:raise RuntimeError('timeout')
finally:
    for _ in range(5):
        if not rclpy.ok():break
        pub.publish(Twist());time.sleep(.04)
    n.destroy_node();rclpy.try_shutdown()
