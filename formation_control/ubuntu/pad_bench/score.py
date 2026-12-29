import math,csv,bisect,statistics
from pathlib import Path
def read(f):
    with f.open() as fp:return [list(map(float,r)) for r in csv.reader(fp) if r and r[0]!='stamp']
with open('metrics.csv','w') as out:
    w=csv.writer(out);w.writerow('mode run avg_cm peak_cm gap_peak_cm lead_max_step_deg follower_total_deg tail_total_deg tail_peak_steer_deg tail_peak_rate_dps'.split())
    for d in Path('.').glob('run.*'):
        cs=[read(d/(str(i)+'.csv')) for i in (1,2,3) if (d/(str(i)+'.csv')).exists()]
        if len(cs)<3 or any(not c or c[-1][0]<23.8 for c in cs):continue
        r=read(d/'truth.csv');times=[p[0]-cs[0][0][1]+cs[0][0][0] for p in r];assert times[-1]>23.6
        gap=[];err=[]
        for j,t in enumerate(times):
            if not 6<=t<=(26 if (d/'type').read_text().strip()=='extended' else 22):continue
            p=r[j]
            err.append(100*min(math.dist(p[8:10],q[2:4]) for q in r[bisect.bisect_left(times,t-10):j+1]))
            for k,c in zip((5,8),cs[1:]):
                v=min(c,key=lambda x:abs(x[0]-t))[2]
                gap.append(100*abs(math.dist(p[k:k+2],p[k-3:k-1])-1.5-.27*v))
        steps=[[abs(math.degrees(a[3]-b[3])) for a,b in zip(c,c[1:]) if 3<a[0]<(25 if (d/'type').read_text().strip()=='extended' else 21)] for c in cs]
        rate=max(abs(math.degrees(a[3]-b[3]))/(b[0]-a[0]) for a,b in zip(cs[2],cs[2][1:]) if 3<a[0]<(25 if (d/'type').read_text().strip()=='extended' else 21))
        row=[(d/'type').read_text().strip(),d.name,*[round(x,3) for x in (statistics.mean(err),max(err),max(gap),max(steps[0]),sum(steps[1]),sum(steps[2]),max(abs(math.degrees(a[3])) for a in cs[2]),rate)]]
        print(*row);w.writerow(row)
