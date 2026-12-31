from pathlib import Path
import shutil,json
root=Path('../../trio-column3112');root.mkdir()
shutil.copy(__file__,root/'setup.py')
s=Path('drive.py').read_text().replace('plan.solve(t,pos,[r for r in box if r[0]-pos[0][0]<3.25])','plan.schedule(t,pos,box)')
s=s.replace('ref(t,*initial[j])','plan.traj(t,j)').replace('ref(t,*initial[0])','plan.traj(t,0)')
s=s.replace('print(t,*[plan.target(t if halt is None else halt,j)[0] for j in range(3)],sep=',"""print(t,*[v for j in range(3) for v in plan.traj(t if halt is None else halt,j)[3:]],0 if plan.merge is None else plan.merge[4][1],int(plan.release is not None),sep=""")
s=s.replace('a,v,w=ref(t,x,y)','a,v,w,xd,yd=plan.traj(t,i)').replace('ref(t+.02,x,y)','plan.traj(t+.02,i)').replace('ref(t-.02,x,y)','plan.traj(t-.02,i)').replace('ex=pos[0][0]-','ex=pos[0][0]+xd-').replace('ey=plan.target(t,i)[0]-','ey=yd-')
for i,name in enumerate(['left','right','plain','closed']):
 d=root/name;d.mkdir()
 for n in ['base.sdf','libRecorder.so','front.py','batch']:shutil.copy(n,d)
 (d/'run.sh').write_text(Path('run.sh').read_text().replace('DOMAIN_ID=88','DOMAIN_ID='+str(81+i)))
 (d/'drive.py').write_text(s)
 (d/'plan.py').write_text(Path('plan.py').read_text().replace('T=30.999999','T=39.999999')+"# Direct lane merging and release. Quintic geometry in longitudinal progress.\nmerge=None\nrelease=None\ndef ramp(t,d=7.,a=.75):\n    if t<=0:return 0.,0.\n    if t>=d:return 1.,0.\n    if t>d/2:\n        f,v=ramp(d-t,d,a);return 1-f,v\n    if t<a:return .5*t*t/a/(d-a),t/a/(d-a)\n    return (t-.5*a)/(d-a),1/(d-a)\ndef schedule(t,pos,boxes):\n    global merge,release\n    if merge is not None:\n        if release is None and min(p[0] for p in pos)>merge[1]+.65:release=t\n        return True\n    for x,y,w in boxes:\n        if y<=0 or not 2.95<x-pos[0][0]<3.4:continue\n        for X,Y,W in boxes:\n            if Y>=0 or abs(x-X)>.2:continue\n            top=y-w/2;bot=Y+W/2\n            if not (1.05<top-bot<2.24 and abs(top+bot)<.3):continue\n            near=min((1,2),key=lambda i:abs(pos[i][1]-(top+bot)/2))\n            rank=[0,2,2];rank[near]=1\n            merge=(t,x,pos[0][0],(top+bot)/2,rank,[target(t,j) for j in range(3)])\n            return True\n    return solve(t,pos,[b for b in boxes if b[0]-pos[0][0]<3.25])\ndef traj(t,i):\n    if merge is None:\n        a,v,w=ref(t,0,lane[i])\n        return a,v,w,0.,target(t,i)[0]\n    t0,g,x0,center,rank,init=merge\n    u=t-t0;f,r=ramp(u)\n    d=rank[i]*1.25\n    F,R=(0.,0.) if release is None else ramp(t-release,12.,4.)\n    dx=-d*(f-F)\n    z=.5*u+dx-1.25*F\n    speed=.5-d*r+(d-1.25)*R\n    L1=g-x0-.62\n    if release is None:\n        y,p,q=spline(*init[i],center,L1,max(0.,min(1.,z/L1)))\n    else:\n        length=2.75\n        y,p,q=spline(center,0.,0.,lane[i],length,max(0.,min(1.,(z-.5*(release-t0)+d)/length)))\n    return m.atan(p),speed*m.sqrt(1+p*p),speed*q/(1+p*p),dx,y\n")
 spawn=Path('spawn.py').read_text()
 g=json.loads(Path('geometry').read_text())
 if i==1:
    spawn=spawn.replace('3 0.9 .35','3 -0.9 .35');g[0][1]=-.9
 if i==2:
    spawn='\n'.join(l for l in spawn.splitlines() if 'block0' not in l);g=g[1:]
 if i==3:
    spawn=spawn.replace('1.75 .35','1.35 .35');g[1][1]=1.35;g[2][1]=-1.35
 (d/'spawn.py').write_text(spawn)
 (d/'geometry').write_text(json.dumps(g))
(root/'launch').write_text('for i in left right plain closed;do (cd $i; bash batch >log 2>&1) & done; wait\n')