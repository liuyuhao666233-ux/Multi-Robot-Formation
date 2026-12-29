from control import *
import rclpy,time,sys
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
i=int(sys.argv[1])
rclpy.init(args=[])
n=rclpy.create_node('local_car_'+str(i))
pub=n.create_publisher(Twist,f'/car{i}/cmd_vel',1)
import os
from paths import driver,end,paced,clock
from sensor_msgs.msg import Imu
from rclpy.qos import qos_profile_sensor_data
from collections import deque
mode=os.getenv("MODE","history")
assert mode in ("raw","imu","history","adaptive","fixed47","joint")
back=.32 if mode in ("adaptive","joint") else (.47 if mode=="fixed47" else .82)
kappa=0.
data={}; heads={}; zero={}; prev={}; trail=deque(maxlen=160)
def imu(j,m):
    q=m.orientation
    a=atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    heads[j]=(a-zero.setdefault(j,a),m.header.stamp.sec+m.header.stamp.nanosec*1e-9)

def update(j,m):
    p=m.pose.pose;q=p.orientation
    raw=(p.position.x+[0,0,-1.7,-3.05][j],p.position.y,atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z)),m.twist.twist.linear.x,m.header.stamp.sec+m.header.stamp.nanosec*1e-9,time.monotonic())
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
ids=[i] if i==1 else [i,i-1]
subs=[n.create_subscription(Odometry,f'/car{j}/odom',lambda m,j=j:update(j,m),qos_profile_sensor_data) for j in ids]
subs.extend(n.create_subscription(Imu,f'/car{j}/imu',lambda m,j=j:imu(j,m),qos_profile_sensor_data) for j in ids)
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
        d,a,v=observe(p,data[i-1]) if i>1 else (0,0,0)
        speed,b=(paced(t,p) if mode=="joint" else driver(t,p)) if i==1 else follow(d,a,v)
        if mode in ("history","adaptive","fixed47","joint") and i>1:
            q=data[i-1]
            if not trail or dist(q[:2],trail[-1][:2])>.015:trail.append(q)
            if mode in ("adaptive","joint"):
                for old in reversed(trail):
                    chord=dist(q[:2],old[:2])
                    if chord>=.4:
                        sample=2*abs(sin((q[2]-old[2])/2))/chord
                        kappa+=.2*(min(1.,sample)-kappa)
                        break
                desired=min(.62,.32+.5*kappa,max(.12,d-.85))
                if mode=="joint":
                    desired=min(.80,.52+.48*kappa,max(.16,d-.69))
                    # Compensate the projected relative speed along the gap.
                    ff=v*cos(q[2]-p[2]-a)/max(.8,cos(a))
                    speed=max(0,min(.95,ff+1.05*(d-1.5)))
                back+=clip(desired-back,.025)
            # Aim at an earlier point on the predecessor path.
            for point in reversed(trail):
                if dist(point[:2],q[:2])>=back:
                    u,alpha,_=observe(p,point)
                    if u>.35 and cos(alpha)>0:b=follow(u,alpha,v)[1]
                    break
        if t>end+4:speed=0.
        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05
        prev_t=t
        speed=p[3]+clip(speed-p[3],.6*dt)
        m=Twist();m.linear.x=float(speed);m.angular.z=speed*tan(b)/L;pub.publish(m)
        print(t,p[4],*p[:4],d,speed,b,kappa,back,clock(t)[0] if mode=="joint" else t,sep=',',flush=True)
    else:raise RuntimeError('timeout')
finally:
    for _ in range(5):
        if not rclpy.ok():break
        pub.publish(Twist());time.sleep(.04)
    n.destroy_node();rclpy.try_shutdown()
