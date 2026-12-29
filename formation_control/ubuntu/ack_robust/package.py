import peaks
import csv,statistics,zipfile
from pathlib import Path
rows=list(csv.DictReader(open('results.csv')))
assert len(rows)==7 and {(r['prediction'],r['seed']) for r in rows}=={(g,s) for g in '01' for s in ['41','42','43']}|{('clean','0')}
events=list(csv.DictReader(open('events.csv')))
for g in '01':
    a=[r for r in rows if r['prediction']==g and r['completed']=='1']
    b=[r for r in events if r['prediction']==g and r['detected_after_end_s']]
    print(g,len(a),len(b))
    if a:print('mae tail gap in cm',*[round(statistics.mean(float(r[k]) for r in a)*100,3) for k in ['blackout_mae_m','tail_peak_m','gap_peak_m']])
    if b:print('max recovery delay, actual gap MAE cm',max(float(r['detected_after_end_s']) for r in b),statistics.mean(float(r['actual_gap_mae_cm']) for r in b))
with zipfile.ZipFile('round9.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in Path('.').rglob('*'):
        if p.is_file() and (p.suffix in ['.py','.sh','.sdf','.csv','.htm','.html','.cjs','.md','.log'] or p.name in ('config','mode','route','scene')):z.write(p)
with zipfile.ZipFile('round9.zip') as z:assert z.testzip() is None
