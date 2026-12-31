from pathlib import Path
import shutil
root=Path('../trio-mpc3112');root.mkdir()
shutil.copy(__file__,root/'build.py')
for f in ['eval.py','export.py']:shutil.copy(f,root)
src=Path('v2_box/drive.py').read_text()
src=src.replace('stopped=False',"""import planner
lastplan=-1
box=None
trace=open(sys.argv[1]+'/mpc.csv','w',buffering=1)
stopped=False""")
a=src.index('            if plan.begin')
b=src.index('        if not fresh',a)
src=src[:a]+"""            if int(t*5+1e-5)>lastplan and not stopped:
                lastplan=int(t*5+1e-5)
                start_cpu=time.perf_counter()
                # Estimate a single static axis-aligned block from forward returns.
                if box is None:
                    cloud=[(X+.36+pos[j][0],Y+pos[j][1]) for j in range(3) for X,Y in points(j) if X>.6]
                    if len(cloud)>=5:
                        front=min(x for x,y in cloud)
                        ys=[y for x,y in cloud if x<front+.45]
                        box=(front+.16,(min(ys)+max(ys))/2,max(.32,max(ys)-min(ys)+.05))
                angle,w,_=plan.path(t)
                sol=planner.solve(pos[0][0],pos[0][1],yaw[1],w/V,box)
                if sol is None:blocked=True
                else:
                    plan.anchor=t;plan.base=angle;plan.rate=w
                    plan.slope=(float(sol[0][2])*V-w)/.2
                    plan.side=1 if plan.slope>0 else -1
                print(t,1000*(time.perf_counter()-start_cpu),int(sol is None),*(box or (0,0,0)),sep=',',file=trace)
"""+src[b:]
src=src.replace('if not fresh or clear<.53','if blocked or not fresh or clear<.53')
plan="""import math as m
V=.5
T=27.
L=.36
side=0
anchor=base=rate=slope=0.
def path(t):
    u=t-anchor
    return base+rate*u+.5*slope*u*u,rate+slope*u,slope
def ref(t,x,y):
    a,w,dw=path(t)
    return a,V-w*y,w
def offsets(dx):return [(0.,0.),(dx,.9),(dx,-.9)]
"""
for i,name in enumerate(['box','right','side','wall','empty']):
 d=root/name;d.mkdir()
 b=Path('v2_'+name)
 for f in ['spawn.py','base.sdf','front.py','libRecorder.so','batch','geometry','run.sh']:shutil.copy(b/f,d)
 (d/'drive.py').write_text(src)
 (d/'plan.py').write_text(plan)
 (d/'planner.py').write_text("\"\"\"Sample-based formation MPC, simulation only. Python 3 + NumPy.\"\"\"\nimport numpy as np, time, json, math, csv\nfrom pathlib import Path\nOUT=Path(__file__).parent\nY=np.array([0.,.9,-.9])\nL=.36\ncases={'center':(5,0,.32),'offset':(5,.12,.5),'side':(3,.9,.36),'wall':(3,0,8),'clear':None}\ndef gap(x,y,b):\n    if b is None:return np.full_like(x,np.inf)\n    return np.hypot(np.maximum(abs(x-b[0])-.16,0),np.maximum(abs(y-b[1])-b[2]/2,0))-.32\n\n# Parameterize finite control sequences by lateral endpoint and arrival distance.\n# Quintics preserve y, slope and curvature at each replan. After arrival, go straight.\ngoal,D=np.meshgrid([0,.6,-.6,1.3,-1.3,1.65,-1.65,1.9,-1.9,2.2,-2.2],np.arange(1.6,4.61,.2))\ngoal,D=goal.reshape(-1,1),D.reshape(-1,1)\nS=np.arange(0,5.01,.05)[None,:]\nU=np.minimum(S/D,1)\ndef solve(x,y,h,k,b):\n    p=math.tan(h); a=k*(1+p*p)**1.5\n    B=p*D; C=.5*a*D**2; R=goal-y\n    F=10*R-6*B-3*C;G=-15*R+8*B+3*C;H=6*R-3*B-C\n    u=U\n    yy=y+u*(B+u*(C+u*(F+u*(G+u*H))))\n    dy=(B+u*(2*C+u*(3*F+u*(4*G+u*5*H))))/D\n    dd=(2*C+u*(6*F+u*(12*G+u*20*H)))/D**2\n    K=dd/(1+dy**2)**1.5\n    co=1/np.sqrt(1+dy**2);si=dy*co\n    legal=np.max(abs(K),axis=1)<.63\n    margin=np.full(len(K),10.)\n    for offset in Y:\n        factor=1-offset*K\n        steering=np.arctan(L*K/factor)\n        legal &= (abs(steering).max(1)<=.48)&(abs(np.diff(steering,axis=1)).max(1)<=.105)\n        if b:\n            g=gap(x+S-offset*si+.18*co,yy+offset*co+.18*si,b)\n            margin=np.minimum(margin,g.min(1))\n    legal &= margin>=.23\n    # Cost for tracking, control effort and steering smoothness.\n    cost=np.mean(yy**2+1.8*K**2+.37*dy**2,axis=1)+.12*goal[:,0]**2+65*np.mean(np.diff(K,axis=1)**2,axis=1)\n    cost+=6*np.maximum(.30-margin,0)**2\n    if not legal.any():return None\n    i=np.argmin(np.where(legal,cost,np.inf))\n    return K[i],co[i]\n")
(root/'launch').write_text('for i in box right side wall empty; do (cd $i; bash batch >log 2>&1) & done; wait\n')