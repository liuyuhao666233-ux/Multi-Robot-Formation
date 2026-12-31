from plan import *
import csv,itertools,sys
def simulate(hz,scale=1):
    poses=[(x,y,0.) for x,y in START]
    gap=99; angle=peak=err=0;low=1
    with open('trial%d_%g.csv'%(hz,scale),'w') as f:
        out=csv.writer(f);out.writerow(['t']+[z+str(j) for j in (1,2,3) for z in ['x','y','yaw','v','steer']])
        for k in range(T*hz+1):
            t=k/hz
            gap=min(gap,*(m.dist(a[:2],b[:2]) for a,b in itertools.combinations(poses,2)))
            row=[t]
            for i,(x,y,h) in enumerate(poses):
                r,v,w=reference(i,V*t)
                err=max(err,m.dist((x,y),r[:2]))
                steer=m.atan(L*w/v)
                angle=max(angle,abs(m.degrees(steer)));peak=max(peak,v);low=min(low,v)
                row.extend([x,y,h,v,steer])
                if i==2:v*=scale;w*=scale
                a=h+w/(2*hz)
                poses[i]=(x+v*m.cos(a)/hz,y+v*m.sin(a)/hz,h+w/hz)
            out.writerow(row)
    print(hz,scale,'gap, deg, vmin, vmax, peak pose error(m)',gap,angle,low,peak,err)
    assert gap>.85 and angle<28 and low>0 and peak<.8
    if scale==1:assert err<.01
if __name__=='__main__':
    for hz in (20,100):simulate(hz)
    simulate(100,.99)
