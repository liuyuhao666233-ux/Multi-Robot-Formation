import math,csv,statistics,json,bisect
from pathlib import Path
def load(f):
    with f.open() as s:return [[float(v) for v in r] for r in csv.reader(s) if r and r[0]!='stamp']
def calc(d):
    T,h,D=map(float,(d/'config').read_text().split())
    cars=[load(d/f'{j}.csv') for j in [1,2,3]]
    assert all(c[0][0]<.1 and c[-1][0]>13.9 and abs(c[-1][5])<.01 for c in cars)
    t0=cars[0][0][1]-cars[0][0][0]
    pos=load(d/'truth.csv')
    assert pos[-1][0]-t0>13.8
    times=[[x[0] for x in c] for c in cars]
    series=[]
    for p in pos:
        t=p[0]-t0
        if not 0<=t<=13.9:continue
        gaps=[math.dist(p[k:k+2],p[k-3:k-1]) for k in (5,8)]
        speeds=[c[max(0,bisect.bisect_right(a,t)-1)][5] for c,a in zip(cars,times)]
        series.append([t,*gaps,*speeds])
    final=[r for r in series if r[0]>=13]
    for k in [2,5,8]:
        assert max(math.dist(r[k:k+2],pos[-1][k:k+2]) for r in pos if r[0]-t0>=13)<.002
    rows=[]
    for i in (1,2):
        moving=[r for r in series if 7<=r[0]<=11.9]
        cruise=[r for r in series if 6<=r[0]<7]
        avg=statistics.mean
        gap=avg(r[i] for r in final)
        errors=[r[i]-D-h*r[i+3] for r in moving]
        br=next(r[0] for r in moving if r[i+3]<.60)
        stop=max(r[0] for r in series if r[i+3]>.01)
        row=[d.name,T,h,D,i+1,avg(r[i] for r in cruise),avg(r[i+3] for r in cruise),gap,(gap-D)*100,(gap-1.5)*100,min(r[i] for r in moving),max(map(abs,errors))*100,avg(map(abs,errors))*100,br,stop,max(abs(r[i]-gap) for r in final),avg(r[i] for r in series if 11.7<=r[0]<=11.95)]
        rows.append([round(x,6) if isinstance(x,float) else x for x in row])
    return rows,[[round(x,5) for x in r] for r in series[::3]]
runs=[]
for d in Path('.').glob('run.??????'):
    try:runs.append(calc(d))
    except (AssertionError,IndexError,FileNotFoundError,StopIteration,ValueError):print('incomplete',d)
runs.sort(key=lambda x:x[0][0][1:4])
with open('metrics.csv','w') as f:
    w=csv.writer(f);w.writerow('run delay headway d0 car cruise_gap_m cruise_speed final_gap_m signed_cm vs150_cm brake_min_m brake_peak_cm brake_mae_cm below060_s last_motion_s final_spread_m pre_cutoff_m'.split())
    for rows,z in runs:
        w.writerows(rows);print(*rows[1][:15])
if Path('view.htm').exists():Path('validation.html').write_text(Path('view.htm').read_text().replace('DATASET',json.dumps(runs)))
