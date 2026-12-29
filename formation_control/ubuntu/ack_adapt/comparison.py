import csv,statistics
from pathlib import Path
def read(f):
 with open(f) as s:return list(csv.DictReader(s))
checks={a['run']:a for a in read('checks.csv')}
rows=read('metrics.csv')
with open('summary.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f)
 w.writerow(['route','mode','run','peak_cm','mean_cm','p95_cm','gap_peak_cm','gap_mean_cm','back_min_m','back_mean_m','back_max_m'])
 for mode in ['history','fixed47','adaptive']:
    values=[]
    for a in rows:
        if a['mode']!=mode:continue
        b=checks[a['run']]
        assert float(b['max_control_interval_s'])<.16 and float(b['final_motion_m'])<.001
        vals=[round(float(v)*100,2) for v in [a['C3_peak_m'],b['tail_mean_m'],b['tail_p95_m'],a['gap_peak_m'],b['gap_mean_m']]]
        values.append(vals)
        with open(Path(a['run'])/'3.csv') as s:back=[float(r[10]) if len(r)>10 else .82 for r in csv.reader(s) if float(r[0])>=5]
        w.writerow([a['route'],mode,a['run'],*vals,round(min(back),3),round(statistics.mean(back),3),round(max(back),3)])
    if len(values)==4:
        av=[round(statistics.mean(v),2) for v in zip(*values)]
        print(mode,av)
        w.writerow(['equal_weight_mean',mode,'',*av])
