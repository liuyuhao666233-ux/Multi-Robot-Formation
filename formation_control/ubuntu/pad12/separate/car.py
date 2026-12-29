from control import *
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
vpub=n.create_publisher(Float64,f'/car{i}/speed',1)
seen=-1.;vtime=-1.;vel=0.;q=None
from channel import Fault
h=float(os.environ['H'])
d0=float(os.environ['D'])
fault_file=root/f"halt{i}"
def paused(reason):
    pub.publish(Twist())
    if not fault_file.exists():
        fault_file.write_text(reason)
        (root/'latched').touch()
        print(time.monotonic(),i,reason,flush=True)
    (root/'drive').unlink(missing_ok=True)
def drive():
    if (root/'latched').exists():return False,0.,0.
    try:
        stamp,v,b=json.loads((root/'drive').read_text())
        if time.monotonic()-stamp<.35:return True,v,b
    except (OSError,ValueError):pass
    return False,0.,0.
seed=int(os.getenv("SEED","41"))
robust=os.getenv("GUARD","1")=="1"
fault=Fault(seed*10+i)
tx=-1; misses=0; captures=0; hidden=False
def speed_only(m):
    global vel,vtime,tx
    if t0 is not None:
        now=data[i][4]
        if now-tx>=.049:
            fault.send(now,m.data)
            tx=now
        return
    vel=m.data
    vtime=time.monotonic()
def scan(m):
    global seen,q,misses,captures,hidden
    if i==3 and (root/"simulate_loss").exists():return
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
    subs.append(n.create_subscription(Float64,f'/car{i-1}/speed',speed_only,qos_profile_sensor_data))
brake=None;stable=None;start=time.monotonic();t0=None;last=-1
try:
    while rclpy.ok():
        rclpy.spin_once(n,timeout_sec=.05)
        if len(data)<len(ids) or any(time.monotonic()-p[-1]>.4 for p in data.values()):
            pub.publish(Twist())
            stable=None
            if t0 is not None:
                paused('odom')
                continue
            if time.monotonic()-start>15:raise RuntimeError(f'stale streams car{i}: {data} {heads}')
            continue
        p=data[i]
        if i>1 and t0 is not None:
            incoming=fault.poll(p[4])
            if incoming is not None:vel=incoming;vtime=p[4]
        vpub.publish(Float64(data=float(p[3])))
        if i>1 and (q is None or p[4]-seen>.35 or (time.monotonic() if t0 is None else p[4])-vtime>.35):
            pub.publish(Twist())
            if t0 is not None:
                paused('scan' if q is None or p[4]-seen>.35 else 'speed')
                continue
            if time.monotonic()-start>20:raise RuntimeError(f"lost local target car{i}, time={p[4]}, seen={seen}")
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
        if fault_file.exists():
            if i>1 and (p[4]-seen>.14 or p[4]-vtime>.16):
                pub.publish(Twist())
                continue
            fault_file.unlink(missing_ok=True)
            print(time.monotonic(),i,'received fresh data',flush=True)
        t=p[4]-t0

        if int(t*20+1e-6)==int(last*20+1e-6):continue
        last=t
        target=q
        age=max(0,p[4]-seen)
        if i>1 and robust and age>.10:
            step=min(.30,age)*min(.9,max(0,vel))
            target=(q[0]+step*cos(heading),q[1]+step*sin(heading),0)
        d,a,v=observe(p,(*target[:3],vel)) if i>1 else (0,0,0)
        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05
        prev_t=t
        armed,speed,b=drive()
        if i==1:
            last_b=globals().get('filtered',0.)
            rate=radians(60 if abs(b)<.001 else 38)
            filtered=last_b+clip(b-last_b,rate*dt) if armed else 0.
            b=filtered
            speed=min(speed,.65-.18*abs(b)/radians(13))
        elif i>1:
            b=follow(d,a,v)[1]
        if i>1:
            if seen>last_scan and (not trail or dist(q[:2],trail[-1][:2])>.022):
                last_scan=seen
                for old in reversed(trail):
                    if dist(old[:2],q[:2])>=.22:
                        yaw=atan2(q[1]-old[1],q[0]-old[0])
                        heading+=.55*remainder(yaw-heading,tau)
                        break
                trail.append((q[0],q[1],heading,vel))
                for old in reversed(trail):
                    chord=dist(q[:2],old[:2])
                    if chord>=.4:
                        kappa+=.2*(min(1.,2*abs(sin((heading-old[2])/2))/chord)-kappa)
                        break
            desired=min(.42,max(.16,d-1.04))
            back+=clip(desired-back,.025)
            ff=v*cos(heading-p[2]-a)/max(.8,cos(a))
            speed=max(0,min(.95,(ff+1.05*(d-d0))/(1+1.05*h)))
            for point in reversed(trail):
                if dist(point[:2],target[:2])>=back:
                    u,alpha,_=observe(p,point)
                    if u>.35 and cos(alpha)>0:b=follow(u,alpha,v)[1]
                    break

        speed=p[3]+clip(speed-p[3],.6*dt)
        if not armed:speed=b=0.
        m=Twist();m.linear.x=float(speed);m.angular.z=speed*tan(b)/L;pub.publish(m)
        tmp=root/f"state{i}.tmp"
        tmp.write_text(json.dumps([time.monotonic(),t,p[0]-1.5*(i-1),p[1],p[2],p[3],d,b,armed]))
        tmp.replace(root/f'state{i}')
finally:
    for _ in range(5):
        if not rclpy.ok():break
        pub.publish(Twist());time.sleep(.04)
    n.destroy_node();rclpy.try_shutdown()
