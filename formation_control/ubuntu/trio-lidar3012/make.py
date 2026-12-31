from pathlib import Path
import xml.etree.ElementTree as ET,shutil
root=Path('../trio-lidar3012');root.mkdir(exist_ok=True)
shutil.copy(__file__,root/'make.py')
for i in range(2):
 b=Path(str(i));d=root/str(i);d.mkdir(exist_ok=True)
 for f in ['plan.py','front.py','score.py','libRecorder.so','spawn.py']:shutil.copy(b/f,d)
 tree=ET.parse(b/'base.sdf')
 for l in tree.iter('lidar'):
    for key,val in zip(('samples','min_angle','max_angle'),('541','-2.35619449','2.35619449')):l.find('scan/horizontal/'+key).text=val
    l.find('range/max').text='4'
    l.append(ET.fromstring('<noise><type>gaussian</type><mean>0</mean><stddev>0.01</stddev></noise>'))
 import copy
 leader=tree.find("world/model[@name='car1']/link[@name='base']")
 assert leader.find("sensor[@type='gpu_lidar']") is None
 laser=copy.deepcopy(tree.find("world/model[@name='car2']/link[@name='base']/sensor[@type='gpu_lidar']"))
 laser.find('topic').text='/car1/scan'
 leader.append(laser)
 tree.write(d/'base.sdf')
 (d/'run.sh').write_text((b/'run.sh').read_text().replace('args=()','args=("/car1/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan" "/car2/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan" "/car3/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan")').replace('DOMAIN_ID='+str(101+i),'DOMAIN_ID='+str(87+i)))
 (d/'batch').write_text((b/'batch').read_text().replace('D E','E').replace('-1.5 0',['-1.5','0'][i]))
 src=(b/'drive.py').read_text()
 src=src.replace('start=time.monotonic()',"""from sensor_msgs.msg import LaserScan
scans={}
raw=open(sys.argv[1]+'/ranges.csv','w',buffering=1)
def cb(j,msg):
    stamp=msg.header.stamp.sec+1e-9*msg.header.stamp.nanosec
    scans[j]=(stamp,msg)
    print(stamp,j,msg.angle_min,msg.angle_increment,*[round(x,5) for x in msg.ranges],sep=',',file=raw)
subs.extend(node.create_subscription(LaserScan,f'/car{j+1}/scan',lambda z,j=j:cb(j,z),qos_profile_sensor_data) for j in (0,1,2))
hits=open(sys.argv[1]+'/hits.csv','w',buffering=1)
start=time.monotonic()""")
 a=src.index('            with open(sys.argv[1]+\'/truth.csv\'')
 z=src.index('        for i,p in enumerate(pub):',a)
 src=src[:a]+"""            lastfix=int(t+1e-6)
            for j in (1,2):
                if j not in scans:continue
                stamp,msg=scans[j]
                age=now-stamp
                if not -.025<=age<.15:continue
                rot=lambda ang:complex(m.cos(ang),m.sin(ang))
                h=yaw[j+1]
                dv=ref(t,*initial[j])[1]*rot(h)-V*rot(yaw[1])
                pred=(complex(pos[0][0]-pos[j][0],pos[0][1]-pos[j][1])+dv*(age-.01))/rot(h)-.36
                pts=[]
                for n,r in enumerate(msg.ranges):
                    if not .12<r<4:continue
                    angle=msg.angle_min+n*msg.angle_increment
                    if abs(r*rot(angle)-pred)<.16:pts.append((angle,r))
                if len(pts)<5:continue
                angle=(pts[0][0]+pts[-1][0])/2
                centers=sorted(r*m.cos(u-angle)+m.sqrt(max(0,.085**2-(r*m.sin(u-angle))**2)) for u,r in pts)
                center=centers[len(centers)//2]*rot(angle)
                if abs(center-pred)>.08:continue
                rel=-(center+.36)*rot(h)+dv*(age-.01)
                print(t,now,j,stamp,len(pts),rel.real,rel.imag,sep=',',file=hits)
                for k,v in enumerate((rel.real,rel.imag)):
                    pos[j][k]+=.12*(pos[0][k]+v-pos[j][k])
"""+src[z:]
 (d/'drive.py').write_text(src)
