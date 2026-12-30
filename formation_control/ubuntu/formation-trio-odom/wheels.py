import math as m,sys,csv,bisect
from pathlib import Path
def forward_displacement(pose0,pose1):
    x0,y0,yaw0=pose0
    x1,y1,yaw1=pose1
    dyaw=m.atan2(m.sin(yaw1-yaw0),m.cos(yaw1-yaw0))
    mid=yaw0+.5*dyaw
    return (x1-x0)*m.cos(mid)+(y1-y0)*m.sin(mid)
def read(name):
 with open(p/name) as f:
    if name=='truth.csv':next(f)
    return [list(map(float,l)) for l in csv.reader(f)]
for arg in sys.argv[1:]:
 p=Path(arg); w=read('truth.csv.wheel');a=read('truth.csv');o=read('signals.csv');start=read('clock.csv')[0][1]
 print(p)
 for i in [2]:
    j=1+6*i;h=2+3*i
    for lo,hi in [(41,51),(51,53.9)]:
        iw=bisect.bisect_left([r[0] for r in w],start+lo-1e-5)
        ia=bisect.bisect_left([r[0] for r in a],start+lo-1e-5)
        rear=front=ground=mismatch=0
        n=round((hi-lo)*100)
        for k in range(n):
            x,y=w[iw+k:iw+k+2];r,s=a[ia+k:ia+k+2]
            assert abs(x[0]-r[0])<.002
            l,b=[.065*(y[j+u]-x[j+u]) for u in range(2)]
            rear+=(l+b)/2
            front+=sum(.0325*(y[j+u]-x[j+u])*m.cos((y[j+u+2]+x[j+u+2])/2) for u in (2,3))
            ground+=forward_displacement(r[h:h+3],s[h:h+3])
            mismatch+=abs((b-l)/.28-(s[h+2]-r[h+2]))
        od=o[round(hi*100)][i+1]-o[lo*100][i+1]
        print(lo,hi,'odom rear front ground rear_err front_err cm yaw_mismatch_rad',*[round(v*100,3) for v in [od,rear,front,ground,rear-ground,front-ground]],round(mismatch,4))
