import math as m
import numpy as np
V=.42
T=27.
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
    if box:
        bx,by,w=box
        gap=np.hypot(np.maximum(abs(X-bx)-.16,0),np.maximum(abs(Y-by)-w/2,0)).min(1)-.32
        ok &= gap>.13
        cost+=15*np.maximum(.19-gap,0)**2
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
