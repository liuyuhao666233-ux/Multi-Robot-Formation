set -eo pipefail
python3 audit.py
python3 dropout.py
python3 - <<'PY'
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import csv,statistics
rows=list(csv.DictReader(open('metrics.csv')))
assert len(rows)==8 and len(set((a['route'],a['mode']) for a in rows))==8
for mode in ['joint','fusion']:
 print(mode,*[round(statistics.mean(float(a[k]) for a in rows if a['mode']==mode),5) for k in ['tail_mean_m','tail_peak_m','gap_peak_m','gap_mean_m','last_motion_s']])
with ZipFile('fusion_experiment.zip','w',ZIP_DEFLATED) as z:
 for f in Path('.').iterdir():
    if f.name!='retry.sh' and f.is_file() and f.suffix in ('.sh','.py','.md','.htm','.html','.sdf','.csv','.cjs'):z.write(f)
 for a in rows+list(csv.DictReader(open('dropouts.csv'))):
    for p in Path(a['run']).iterdir():
        if p.suffix in ('.csv','.log') or p.name in ('mode','route','scene'):z.write(p)
with ZipFile('fusion_experiment.zip') as z:assert z.testzip() is None
PY
