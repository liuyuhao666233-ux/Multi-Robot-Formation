import csv,zipfile,hashlib
from pathlib import Path
rows=list(csv.DictReader(open('metrics.csv')))
expected={(t,h,d,i) for t in [.15,.30] for h,d in [(0,1.5),(0,1.6755),(.25,1.5),(.27,1.5)] for i in (2,3)}
assert len(rows)==16 and {(float(r['delay']),float(r['headway']),float(r['d0']),int(r['car'])) for r in rows}==expected
assert all(abs(float(r['pre_cutoff_m'])-float(r['final_gap_m']))<.005 for r in rows)
for r in rows:
    if r['car']=='3':print(*(r[k] for k in ['delay','d0','headway','final_gap_m','signed_cm','brake_peak_cm','last_motion_s']))
with zipfile.ZipFile('validation10.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in Path('.').rglob('*'):
        if f.is_file() and (f.suffix in ('.py','.sh','.sdf','.csv','.htm','.html','.md','.log','.cjs') or f.name in ('config','route','scene','mode')):z.write(f)
with zipfile.ZipFile('validation10.zip') as z:assert z.testzip() is None
print(hashlib.sha256(Path('validation10.zip').read_bytes()).hexdigest())
