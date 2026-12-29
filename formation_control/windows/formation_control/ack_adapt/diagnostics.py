import math,csv,sys
from pathlib import Path
from bisect import bisect_left
def load(f):
 return [list(map(float,a)) for a in csv.reader(f.open()) if a and a[0]!='stamp']
for d in sorted(Path('.').glob('run.??????')):
 try:
    c=load(d/'1.csv')
    t=c[0][1]-c[0][0]
    r=load(d/'truth.csv')
    times=[a[0] for a in r]
    def near(x):
        j=bisect_left(times,x)
        return min(r[max(0,j-1):j+1],key=lambda p:abs(p[0]-x))
    route=(d/'route').read_text().strip()
    mode=(d/'mode').read_text().strip()
    if route in ('circle','eight'):
        spans=[(4,22)] if route=='circle' else [(4,22),(22,40)]
        for a,b in spans:
            if times[-1]<t+b:continue
            q=[p for p in r if a<=p[0]-t<=b]
            angle=math.degrees(sum(math.remainder(v[4]-u[4],math.tau) for u,v in zip(q,q[1:])))
            print(d,mode,route,a,'yaw',round(angle,2),'closure',round(math.dist(q[0][2:4],q[-1][2:4]),3))
    if mode=='lidar':
        for j in [2,3]:
            rows=load(d/f'{j}.csv')
            k=3*j-1;errors=[];ages=[]
            for x in rows:
                if x[0]<1:continue
                p=near(x[1]);errors.append(abs(x[6]-math.dist(p[k:k+2],p[k-3:k-1])));ages.append(x[1]-x[-1])
            if errors:print(d,j,'N',len(errors),'gap MAE',round(sum(errors)/len(errors),4),'worst',round(max(errors),4),'scan max age',round(max(ages),3))
 except (FileNotFoundError,IndexError):pass
