from pathlib import Path
import csv,math,statistics,bisect
def rows(p):
    with p.open() as f:return [[float(z) for z in a] for a in csv.reader(f) if a and a[0]!='stamp']
with open('events.csv','w') as f:
    w=csv.writer(f);w.writerow('seed prediction car blackout_start_s detected_after_end_s est_mae_cm actual_gap_mae_cm max_age_s'.split())
    for d in sorted(Path('.').glob('run.??????')):
        if not (d/'config').exists():continue
        guard,seed=(d/'config').read_text().split()
        world=rows(d/'truth.csv');times=[p[0] for p in world]
        for i,k in ((2,5),(3,8)):
            car=rows(d/f'{i}.csv')
            for b in (6,15,19):
                samples=[a for a in car if b+.1<=a[0]<b+.2]
                if not samples:continue
                recovery=next((a[0]-b-.2 for a in car if a[0]>=b+.2 and a[9]-a[1]+a[0]>=b+.2-1e-7),None)
                errors=[];gaps=[]
                for a in samples:
                    n=bisect.bisect_left(times,a[1])
                    p=min(world[max(0,n-1):n+1],key=lambda p:abs(p[0]-a[1]))
                    gap=math.dist(p[k:k+2],p[k-3:k-1])
                    errors.append(abs(a[6]-gap)*100);gaps.append(abs(gap-1.5)*100)
                w.writerow([seed,guard,i,b,*[round(x,5) if x is not None else '' for x in [recovery,statistics.mean(errors),statistics.mean(gaps),max(a[1]-a[9] for a in samples)]]])
