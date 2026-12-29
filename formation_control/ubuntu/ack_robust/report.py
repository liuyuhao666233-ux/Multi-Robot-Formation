import math,csv,statistics,bisect,json
from pathlib import Path
def read(path):
    with path.open() as h:return [[float(v) for v in row] for row in csv.reader(h) if row and row[0]!='stamp']
def analyze(d):
    guard,seed=(d/'config').read_text().split() if (d/'config').exists() else ('clean','0')
    cars=[read(d/f'{i}.csv') for i in range(1,4)]
    leader=cars[0]
    origin=leader[0][1]-leader[0][0]
    world=read(d/'truth.csv')
    for x in world:x[0]-=origin
    t=[x[0] for x in world]
    end=min(c[-1][0] for c in cars)
    finish=all(c[-1][-1]>40.7 and abs(c[-1][5])<.02 for c in cars) and t[-1]>end-.25
    if finish:
        for p,q in zip(world,world[1:]):
            if p[0]>end-1 and any(math.dist(p[k:k+2],q[k:k+2])>.01*(q[0]-p[0]) for k in (2,5,8)):finish=False
    refs=[x[0] for x in leader]
    tail=[];gap=[];trace=[];blind=[];age=[];drops=sent=hits=lost=0
    for j,x in enumerate(world):
        if x[0]<0 or x[0]>end:continue
        delta=max(abs(math.dist(x[k:k+2],x[k-3:k-1])-1.5) for k in (5,8))
        if j%4==0:trace.append([round(v,4) for v in (x[0],*x[2:],delta)])
        if 5<=leader[bisect.bisect_left(refs,x[0])][-1]<=39:
            gap.append(delta)
            tail.append(min(math.dist(x[8:10],w[2:4]) for w in world[bisect.bisect_left(t,x[0]-10):j+1]))
    for k,car in zip((5,8),cars[1:]):
        if guard!='clean':
            n,m,u,v=car[-1][13:17]
            hits+=m;lost+=n;sent+=u;drops+=v
        for x in car:
            age.append(x[1]-x[9])
            if any(b+.1<=x[0]<b+.2 for b in (6,15,19)):
                j=bisect.bisect_left(t,x[0])
                w=min(world[max(0,j-1):j+1],key=lambda y:abs(y[0]-x[0]))
                blind.append(abs(x[6]-math.dist(w[k:k+2],w[k-3:k-1])))
    if guard!='clean':finish=finish and hits==6 and sent>0
    row=[d.name,seed,guard,int(finish),end,max(tail) if finish else None,max(gap) if finish else None,statistics.mean(blind) if blind and guard!='clean' else None,max(age),lost,hits,sent,drops]
    return [round(v,5) if isinstance(v,float) else v for v in row],trace
runs=sorted([analyze(d) for d in Path('.').glob('run.??????')],key=lambda x:x[0][1:3])
with open('results.csv','w') as f:
    w=csv.writer(f);w.writerow('run seed prediction completed time_s tail_peak_m gap_peak_m blackout_mae_m max_age_s frames_masked reacquired sent dropped'.split())
    for a,b in runs:w.writerow(a);print(*a)
if Path('template.htm').exists():Path('round9.html').write_text(Path('template.htm').read_text().replace('DATASET',json.dumps(runs)))
