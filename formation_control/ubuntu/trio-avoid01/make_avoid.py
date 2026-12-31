from pathlib import Path
import shutil
root=Path('../trio-avoid01');root.mkdir()
shutil.copy(__file__,root/'make_avoid.py')
b=Path('1')
src=(b/'drive.py').read_text()
src=src.replace('start=time.monotonic()',"""import plan
events=open(sys.argv[1]+'/safety.csv','w',buffering=1)
cache={}
def points(j):
    stamp,msg=scans[j]
    if j not in cache or cache[j][0]!=stamp:
        pts=[]
        for n,r in enumerate(msg.ranges):
            if not .12<r<4:continue
            a=msg.angle_min+n*msg.angle_increment
            pts.append((r*m.cos(a),r*m.sin(a)))
        cache[j]=(stamp,pts)
    return cache[j][1]
stopped=False
blocked=False
start=time.monotonic()""")
src=src.replace('        if sensor is None:',"""        fresh=all(j in scans and -.10<=now-scans[j][0]<.24 for j in range(3))
        clear=5.
        source=-1
        if fresh:
            for j in range(3):
                for X,Y in points(j):
                    if 0<X<clear and abs(Y)<.25:
                        clear=X;source=j
            if plan.begin is None and not blocked and clear<3.81:
                # Decide only on the incoming straight. Too late or no visible way: brake.
                cloud=[(x,y+initial[j][1]) for j in range(3) for x,y in points(j) if x>1.]
                options=[s for s in (1,-1) if not any(abs(x-clear)<.65 and .42<s*y<3.0 for x,y in cloud)]
                if options and clear>3.55 and source==0:
                    plan.begin=t;plan.side=options[0]
                else:blocked=True
        if not fresh or clear<.53:stopped=True
        scale=0. if stopped else min(1.,max(.25,(clear-.4)/1.25)) if blocked else 1.
        print(t,clear,source,scale,plan.side,int(blocked),int(fresh),sep=',',file=events)
        if sensor is None:""").replace('cmd.linear.x=v;cmd.angular.z=max(-limit,min(limit,desired))','cmd.linear.x=v*scale;cmd.angular.z=scale*max(-limit,min(limit,desired))')
plan=(b/'plan.py').read_text()
plan=plan[:plan.index('# 5 s')]+"""begin=None
side=0
def path(t):
    if begin is None:return 0.,0.,0.
    D=8.7
    for start,sign in ((begin,side),(begin+D+4,-side)):
        u=t-start
        if 0<=u<D:
            q=m.pi/D
            return sign*.82*m.sin(q*u)**2,sign*.82*q*m.sin(2*q*u),sign*1.64*q*q*m.cos(2*q*u)
    return 0.,0.,0.
"""+plan[plan.index('def ref'):]
plan=plan.replace('T=38.','T=27.')
for i,(label,x,y,width) in enumerate([('box',5,0,.32),('wall',3,0,8),('side',3,.9,.36),('empty',0,0,0),('right',5,.12,.5)]):
 d=root/label;d.mkdir()
 for f in ['base.sdf','front.py','libRecorder.so','score.py','batch']:shutil.copy(b/f,d)
 (d/'drive.py').write_text(src);(d/'plan.py').write_text(plan)
 (d/'run.sh').write_text((b/'run.sh').read_text().replace('DOMAIN_ID=88','DOMAIN_ID='+str(70+i)))
 spawn=(b/'spawn.py').read_text()
 if width:
    model=f'<model name="block"><static>true</static><pose>{x} {y} .35 0 0 0</pose><link name="solid">'+''.join(f'<{tag} name="{tag}"><geometry><box><size>.32 {width} .7</size></box></geometry></{tag}>' for tag in ['visual','collision'])+'</link></model>'
    spawn=spawn.replace('tree.write',f"tree.find('world').append(ET.fromstring({model!r}))\ntree.write")
 (d/'spawn.py').write_text(spawn)
 (d/'geometry').write_text(f'{x} {y} {width}')
