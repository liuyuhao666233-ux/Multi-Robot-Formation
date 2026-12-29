from control import *
from core import Controller
from adapters import twist_values
controller=Controller()
import rclpy,time,sys
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
i=int(sys.argv[1])
rclpy.init(args=[])
n=rclpy.create_node('local_car_'+str(i))
pub=n.create_publisher(Twist,f'/car{i}/cmd_vel',1)
import os
import json
from pathlib import Path
root=Path(sys.argv[2])
from sensor_msgs.msg import Imu
from rclpy.qos import qos_profile_sensor_data
from collections import deque
mode="joint"
back=.32;kappa=0.;heading=0.;last_scan=-1.
assert mode in ("joint",)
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
from udp_link import configured
link=configured(i)
from ref_udp import RefLink
ref=RefLink(link)
origin=None
truthfile=None
truthpose=None
ref_steer=0.
seen=-1.;vtime=-1.;vel=0.;q=None
from channel import Fault
h=float(os.environ['H'])
d0=float(os.environ['D'])
def drive():
    try:
        stamp,v,b=json.loads((root/'drive').read_text())
        if time.monotonic()-stamp<.35:return True,v,b
    except (OSError,ValueError):pass
    return False,0.,0.
seed=int(os.getenv("SEED","41"))
robust=os.getenv("GUARD","1")=="1"
fault=Fault(seed*10+i)
tx=-1; misses=0; captures=0; hidden=False
def speed_only(value):
    global vel,vtime,tx
    if t0 is not None:
        now=data[i][4]
        if now-tx>=.049:
            fault.send(now,value)
            tx=now
        return
    vel=value
    vtime=time.monotonic()
def scan(m):
    global seen,q,misses,captures,hidden
    stamp=m.header.stamp.sec+m.header.stamp.nanosec*1e-9
    if False:
        hidden=True
        misses+=1
        return
    if i not in data:return
    pts=[(r,m.angle_min+k*m.angle_increment) for k,r in enumerate(m.ranges) if .12<r<2.1]
    if len(pts)<3:
        if seen>=0:print(i,m.header.stamp,len(pts),min(m.ranges),file=sys.stderr)
        return
    r,a=min(pts)
    # Estimate center from angular span of nearest cylindrical post
    angles=[b for x,b in pts if x-r<.095 and abs(b-a)<.19]
    if len(angles)<3:return
    a=(min(angles)+max(angles))/2
    
    if hidden:
        captures+=1
        hidden=False
    p=data[i];u=float(os.getenv("LASER_X",".36"))+(r+.085)*cos(a);v=(r+.085)*sin(a)
    q=(p[0]+u*cos(p[2])-v*sin(p[2]),p[1]+u*sin(p[2])+v*cos(p[2]),0,vel)
    seen=m.header.stamp.sec+m.header.stamp.nanosec*1e-9
if i>1:
    subs.append(n.create_subscription(LaserScan,f'/car{i}/scan',scan,qos_profile_sensor_data))

brake=None;stable=None;start=time.monotonic();t0=None;last=-1
try:
    while rclpy.ok():
        rclpy.spin_once(n,timeout_sec=.05)
        value=link.receive()
        if value is not None and (t0 is None or i in data):speed_only(value)
        if len(data)<len(ids) or any(time.monotonic()-p[-1]>.4 for p in data.values()):
            pub.publish(Twist())
            stable=None
            if t0 is not None or time.monotonic()-start>15:raise RuntimeError(f'stale streams car{i}: {data} {heads}')
            continue
        p=data[i]
        if origin is None:origin=p[:2]
        px=p[0]-origin[0]-1.5*(i-1);py=p[1]-origin[1]
        if truthfile is None:
            try:truthfile=open(root/"truth.csv");truthfile.readline()
            except OSError:pass
        if truthfile is not None:
            for line in truthfile:
                try:
                    row=list(map(float,line.strip().split(",")))
                    if len(row)==17:truthpose=(row[0],*row[2+3*(i-1):5+3*(i-1)])
                except ValueError:pass
        if truthpose is None or abs(p[4]-truthpose[0])>.15:
            pub.publish(Twist())
            if t0 is not None:raise RuntimeError("diagnostic truth stale")
            continue
        _,px,py,truthyaw=truthpose
        if i==1:ref.send(px,py,max(0.,float(p[3])))
        else:ref.receive()
        if i>1 and t0 is not None:
            incoming=fault.poll(p[4])
            if incoming is not None:vel=incoming;vtime=p[4]
        link.send(float(p[3]))
        if i>1 and (q is None or p[4]-seen>.35 or (time.monotonic() if t0 is None else p[4])-vtime>.35):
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
            flags=list(root.glob("ready[12345]"))
            if len(flags)<5:
                pub.publish(Twist())
                if time.monotonic()-start>18:raise RuntimeError("peer unavailable")
                continue
            go=max(float(f.read_text()) for f in flags)+.5
            if p[4]<go:continue
            t0=go;vtime=p[4]
        t=p[4]-t0

        if int(t*20+1e-6)==int(last*20+1e-6):continue
        last=t
        if t>=36:break
        turn=1 if 4<=t<7 or 10<=t<13 else -1 if 7<=t<10 or 13<=t<16 else 0
        armed,speed,b=True,.65 if t<26 else 0.,radians(13)*turn
        speed,b,d=controller.step(i,p,q,seen,vel,t,armed,speed,b,h,d0,robust)
        if i>1 and armed:
            if time.monotonic()-ref.fresh>.35:
                pub.publish(Twist())
                raise RuntimeError("reference timeout")
            steer=ref.ref.steer(px,py,truthyaw,look=.85)
            if steer is not None:
                ref_steer+=clip(steer-ref_steer,radians(38)*.05)
                b=ref_steer
                # Blend spatial leader speed with predecessor speed; preserve local gap feedback and stop authority.
                if vel>.08 and d>1.1:
                    desired=max(0.,min(.95,(.7*ref.ref.speed+.3*vel+1.05*(d-d0))/(1+1.05*h)))
                    desired=min(desired,max(0.,vel+1.05*(d-d0)))
                    speed=p[3]+clip(desired-p[3],.6*.05)
        m=Twist();m.linear.x,m.angular.z=twist_values(speed,b,L);pub.publish(m)
        print(t,p[4],p[3],b,sep=",",flush=True)
        tmp=root/f"state{i}.tmp"
        tmp.write_text(json.dumps([time.monotonic(),t,p[0]-1.5*(i-1),p[1],p[2],p[3],d,b,armed]))
        tmp.replace(root/f'state{i}')
finally:
    for _ in range(5):
        if not rclpy.ok():break
        pub.publish(Twist());time.sleep(.04)
    ref.close()
    link.close()
    n.destroy_node();rclpy.try_shutdown()
