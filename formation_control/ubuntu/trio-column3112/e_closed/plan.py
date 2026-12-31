import math as m
import numpy as np
V=.5
T=46.999999
L=.36
side=0
lane=np.array([0.,.9,-.9])
def offsets(dx):return [(0.,y) for y in lane]
# Receding-horizon candidate lanes. A common progress variable keeps cars abreast.
goals=np.arange(-6,7)*.15
ds=np.arange(0,4.51,.05)
D=np.repeat(np.array([1.6,2.,2.4,2.8,3.2,3.6]),len(goals))[:,None]
u=np.minimum(ds/D,1.)
deltas=np.tile(goals,6)[:,None]
state=np.stack([lane,np.zeros(3),np.zeros(3)],axis=1)
start=0.
coeff=None
def spline(y,p,q,goal,length,u):
 b=p*length;c=.5*q*length**2;r=goal-y
 f=10*r-6*b-3*c;g=-15*r+8*b+3*c;h=6*r-3*b-c
 return (y+u*(b+u*(c+u*(f+u*(g+u*h)))),
 (b+u*(2*c+u*(3*f+u*(4*g+5*h*u))))/length,
 (2*c+u*(6*f+u*(12*g+20*h*u)))/length**2)
def target(t,i):
 if coeff is None:return (lane[i],0.,0.)
 goal,l=coeff[i]
 return spline(*state[i],goal,l,min(1.,(t-start)*V/l))
def ref(t,x,y):
 i=0 if y==0 else 1 if y>0 else 2
 _,p,q=target(t,i)
 return m.atan(p),V*m.sqrt(1+p*p),V*q/(1+p*p)
def solve(t,pos,box):
 global start,state,coeff
 new=np.array([target(t,i) for i in range(3)])
 candidates=[]
 for i,nom in enumerate(lane):
    y,p,q=spline(*new[i],nom+deltas,D,u)
    k=q/(1+p*p)**1.5
    c=1/np.sqrt(1+p*p)
    X=pos[i][0]+ds+.18*c
    Y=y+.18*p*c+(pos[i][1]-new[i,0])*np.exp(-ds)
    ok=(np.max(abs(k),1)<.85)&(np.max(abs(np.diff(k,axis=1)),1)<.23)
    cost=np.mean((y-nom)**2+.35*k**2+.4*p**2,axis=1)+.02*deltas[:,0]**2
    if coeff is not None:
        cost+=.035*(nom+deltas[:,0]-coeff[i][0])**2
    for bx,by,w in box:
        gap=np.hypot(np.maximum(abs(X-bx)-.16,0),np.maximum(abs(Y-by)-w/2,0)).min(1)-.32
        ok &= gap>.13
        cost+=100*np.maximum(.215-gap,0)**2
    cost[~ok]=np.inf
    candidates.append((cost,Y))
 # Star graph: choose both adjacent cars conditionally on each leader trajectory.
 total,center=candidates[0];total=total.copy();choices=[]
 for sign,(cost,Y) in zip([1,-1],candidates[1:]):
    sep=(sign*(Y[None,:,:]-center[:,None,:])).min(2)
    joint=np.where(sep>.70,cost[None,:]+.5*np.maximum(.76-sep,0)**2,np.inf)
    total+=joint.min(1);choices.append(joint.argmin(1))
 j=total.argmin()
 if not np.isfinite(total[j]):return False
 state=new;start=t
 coeff=[(lane[i]+deltas[n,0],D[n,0]) for i,n in enumerate([j,choices[0][j],choices[1][j]])]
 return True
# Direct lane merging and release. Quintic geometry in longitudinal progress.
merge=None
release=None
def ramp(t,d=7.,a=.75):
    if t<=0:return 0.,0.
    if t>=d:return 1.,0.
    if t>d/2:
        f,v=ramp(d-t,d,a);return 1-f,v
    if t<a:return .5*t*t/a/(d-a),t/a/(d-a)
    return (t-.5*a)/(d-a),1/(d-a)
def schedule(t,pos,boxes):
    global merge,release
    if merge is not None:
        if release is None and min(p[0] for p in pos)>merge[1]+.65:release=t
        return True
    for x,y,w in boxes:
        if y<=0 or not 2.95<x-pos[0][0]<3.4:continue
        for X,Y,W in boxes:
            if Y>=0 or abs(x-X)>.2:continue
            top=y-w/2;bot=Y+W/2
            if not (1.05<top-bot<2.24 and abs(top+bot)<.3):continue
            near=min((1,2),key=lambda i:abs(pos[i][1]-(top+bot)/2))
            rank=[0,2,2];rank[near]=1
            merge=(t,x,pos[0][0],(top+bot)/2,rank,[target(t,j) for j in range(3)])
            return True
    return solve(t,pos,[b for b in boxes if b[0]-pos[0][0]<3.25])
def traj(t,i):
    if merge is None:
        a,v,w=ref(t,0,lane[i])
        return a,v,w,0.,target(t,i)[0]
    t0,g,x0,center,rank,init=merge
    u=t-t0
    Fslow,Rslow=ramp(u,18.,2.)
    u-=6.4*Fslow
    mult=1-6.4*Rslow
    f,r=ramp(u)
    d=rank[i]*1.25
    F,R=(0.,0.) if release is None else ramp(t-release,15.,4.)
    dx=-d*(f-F)
    z=.5*u+dx-2.65*F
    speed=(.5-d*r)*mult+(d-2.65)*R
    L1=g-x0-.62
    if release is None:
        y,p,q=spline(*init[i],center,L1,max(0.,min(1.,z/L1)))
    else:
        length=3.3
        y,p,q=spline(center,0.,0.,lane[i],length,max(0.,min(1.,(z-.5*(release-t0-6.4)+d)/length)))
    return m.atan(p),speed*m.sqrt(1+p*p),speed*q/(1+p*p),dx,y
