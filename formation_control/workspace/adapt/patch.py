s=open('node.py').read().replace('mode=os.getenv("MODE","history")','mode="history"')
s=s.replace('p.position.x+[0,0,-1.7,-3.05][j],p.position.y','p.position.x,p.position.y').replace('ids=[i] if i==1 else [i,i-1]','ids=[i]')
s=s.replace('brake=None;', '''from sensor_msgs.msg import LaserScan
seen=-1.;vtime=-1.;vel=0.;q=None
def speed_only(m):
    global vel,vtime
    vel=m.twist.twist.linear.x
    vtime=m.header.stamp.sec+m.header.stamp.nanosec*1e-9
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
    subs.append(n.create_subscription(Odometry,f'/car{i-1}/odom',speed_only,qos_profile_sensor_data))
brake=None;''')
s=s.replace('        if t0 is None:', '''        if i>1 and (q is None or p[4]-seen>.35 or p[4]-vtime>.35):
            pub.publish(Twist())
            if t0 is not None or time.monotonic()-start>20:raise RuntimeError(f"lost local target car{i}, time={p[4]}, seen={seen}")
            continue
        if t0 is None:''').replace('d,a,v=observe(p,data[i-1]) if i>1 else (0,0,0)','d,a,v=observe(p,(*q[:3],vel)) if i>1 else (0,0,0)').replace('            q=data[i-1]','').replace('d,speed,b,sep=', 'd,speed,b,seen,sep=')
open('radar.py','w').write(s)
s=open('run.sh').read().replace('source /opt','export DISPLAY=:0 XAUTHORITY=/run/user/1000/gdm/Xauthority LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=3 MODE=lidar\nsource /opt').replace('convoy.sdf','radar.sdf').replace('python3 node.py','python3 radar.py').replace('/opt/ros/humble/lib/ros_gz_bridge','for i in 2 3; do args+=("/car$i/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan"); done\n/opt/ros/humble/lib/ros_gz_bridge')
open('lidar.sh','w').write(s)
