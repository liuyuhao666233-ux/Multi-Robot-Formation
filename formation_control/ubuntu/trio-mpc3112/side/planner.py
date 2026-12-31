"""Sample-based formation MPC, simulation only. Python 3 + NumPy."""
import numpy as np, time, json, math, csv
from pathlib import Path
OUT=Path(__file__).parent
Y=np.array([0.,.9,-.9])
L=.36
cases={'center':(5,0,.32),'offset':(5,.12,.5),'side':(3,.9,.36),'wall':(3,0,8),'clear':None}
def gap(x,y,b):
    if b is None:return np.full_like(x,np.inf)
    return np.hypot(np.maximum(abs(x-b[0])-.16,0),np.maximum(abs(y-b[1])-b[2]/2,0))-.32

# Parameterize finite control sequences by lateral endpoint and arrival distance.
# Quintics preserve y, slope and curvature at each replan. After arrival, go straight.
goal,D=np.meshgrid([0,.6,-.6,1.3,-1.3,1.65,-1.65,1.9,-1.9,2.2,-2.2],np.arange(1.6,4.61,.2))
goal,D=goal.reshape(-1,1),D.reshape(-1,1)
S=np.arange(0,5.01,.05)[None,:]
U=np.minimum(S/D,1)
def solve(x,y,h,k,b):
    p=math.tan(h); a=k*(1+p*p)**1.5
    B=p*D; C=.5*a*D**2; R=goal-y
    F=10*R-6*B-3*C;G=-15*R+8*B+3*C;H=6*R-3*B-C
    u=U
    yy=y+u*(B+u*(C+u*(F+u*(G+u*H))))
    dy=(B+u*(2*C+u*(3*F+u*(4*G+u*5*H))))/D
    dd=(2*C+u*(6*F+u*(12*G+u*20*H)))/D**2
    K=dd/(1+dy**2)**1.5
    co=1/np.sqrt(1+dy**2);si=dy*co
    legal=np.max(abs(K),axis=1)<.63
    margin=np.full(len(K),10.)
    for offset in Y:
        factor=1-offset*K
        steering=np.arctan(L*K/factor)
        legal &= (abs(steering).max(1)<=.48)&(abs(np.diff(steering,axis=1)).max(1)<=.105)
        if b:
            g=gap(x+S-offset*si+.18*co,yy+offset*co+.18*si,b)
            margin=np.minimum(margin,g.min(1))
    legal &= margin>=.23
    # Cost for tracking, control effort and steering smoothness.
    cost=np.mean(yy**2+1.8*K**2+.37*dy**2,axis=1)+.12*goal[:,0]**2+65*np.mean(np.diff(K,axis=1)**2,axis=1)
    cost+=120*np.maximum(.32-margin,0)**2
    if not legal.any():return None
    i=np.argmin(np.where(legal,cost,np.inf))
    return K[i],co[i]
