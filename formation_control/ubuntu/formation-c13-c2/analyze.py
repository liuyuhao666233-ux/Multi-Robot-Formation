import math,csv,statistics,bisect,sys
from pathlib import Path
def read(f):
    with f.open() as fp:return [list(map(float,a)) for a in csv.reader(fp) if a and a[0]!='stamp']
d=Path(sys.argv[1])
cars=[read(d/f'{i}.csv') for i in range(1,6)]
t0=cars[0][0][1]-cars[0][0][0]
r=read(d/'truth.csv')
for a in r:a[0]-=t0
r=[a for a in r if a[0]>=0]
assert min(c[-1][0] for c in cars)>29.8 and r[-1][0]>29.5
s=[0]
for a,b in zip(r,r[1:]):s.append(s[-1]+math.dist(a[2:4],b[2:4]))
start=next(x for a,x in zip(r,s) if a[0]>=4)
stop=next(x for a,x in zip(r,s) if a[0]>=16)
print('turn section',start,stop,'min gap',min(a[1] for a in r))
with (d/'score.csv').open('w') as f:
 w=csv.writer(f);w.writerow('car coverage_m mean_cm peak_cm rms_cm lag_sec gap_peak_cm stop_gap_m steer_total_deg'.split())
 for j in range(1,5):
    k=2+3*j; c=cars[j]; ts=[a[0] for a in c]; gap=[];samples=[]
    for p in r:
        v=c[min(len(c)-1,bisect.bisect_left(ts,p[0]))][2]
        g=math.dist(p[k:k+2],p[k-3:k-1])
        if 4<=p[0]<=29:gap.append(abs(g-1.5-.27*v)*100)
    for l in range(int((stop-start)/.03)+1):
        m=bisect.bisect_left(s,start+l*.03)
        p=r[m];x,y,b=p[2:5];co,si=math.cos(b),math.sin(b)
        prev=None
        for q in r[m:]:
            dx,dy=q[k]-x,q[k+1]-y
            u=co*dx+si*dy;v=-si*dx+co*dy
            if prev and prev[0]<0<=u:
                z=-prev[0]/(u-prev[0])
                samples.append((abs(prev[1]+z*(v-prev[1]))*100,q[0]-p[0]));break
            prev=(u,v)
    e,t=zip(*samples)
    row=[j+1,*[round(a,3) for a in (.03*len(e),statistics.mean(e),max(e),math.sqrt(statistics.mean(z*z for z in e)),statistics.mean(t),max(gap),g,sum(abs(math.degrees(a[3]-b[3])) for a,b in zip(c,c[1:]) if a[0]<26))]]
    w.writerow(row);print(*row)
