from pathlib import Path
import csv,math,statistics,json
def read(p):
 with p.open() as h:return [list(map(float,r)) for r in csv.reader(h) if r and r[0]!='stamp']
allrows=list(csv.DictReader(open("metrics.csv")))
with open('checks.csv','w') as f:
 w=csv.writer(f);w.writerow('route mode run duration_s max_control_interval_s final_motion_m tail_mean_m tail_p95_m gap_mean_m radar2_mae_m radar3_mae_m'.split())
 for row in allrows:
    d=Path(row['run']);c=[read(d/f'{i}.csv') for i in range(1,4)]
    r=read(d/'truth.csv');t0=c[0][0][1]-c[0][0][0]
    end=dict(corner=29,circle=29,eight=47,random=35)[row['route']]
    dt=max(b[1]-a[1] for car in c for a,b in zip(car,car[1:]))
    motion=max(math.dist(a[k:k+2],r[-1][k:k+2]) for a in r if a[0]>=r[-1][0]-1 for k in (2,5,8))
    gaps=[];tail=[]
    for p in r:
        if not 5<=p[0]-t0<=end+4:continue
        gaps.extend(abs(math.dist(p[i:i+2],p[i-3:i-1])-1.5) for i in (5,8))
        tail.append(min(math.dist(p[8:10],q[2:4]) for q in r if 0<=p[0]-q[0]<=10))
    errs=[]
    if row['mode']=='lidar':
        for k,car in zip((5,8),c[1:]):
            e=[]
            for x in car:
                if x[0]<1:continue
                p=min(r,key=lambda p:abs(x[1]-p[0]))
                e.append(abs(x[6]-math.dist(p[k:k+2],p[k-3:k-1])))
            errs.append(statistics.mean(e))
    vals=[row['route'],row['mode'],d.name,*[round(v,5) for v in (c[0][-1][0],dt,motion,statistics.mean(tail),statistics.quantiles(tail,n=100)[94],statistics.mean(gaps),*errs)]]
    print(*vals);w.writerow(vals)
