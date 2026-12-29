set -eo pipefail
python3 report.py
test "$(wc -l < metrics.csv)" -eq 13 || exit 2
python3 diagnostics.py > diagnostics.txt
python3 validate.py
python3 comparison.py
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv
rows=list(csv.DictReader(open('metrics.csv')))
with ZipFile('adaptive_experiment.zip','w',ZIP_DEFLATED) as z:
 for p in Path('.').iterdir():
    if p.is_file() and p.suffix in ['.csv','.py','.sdf','.htm','.html','.md','.sh','.txt']:z.write(p)
 for row in rows:
    for p in Path(row['run']).iterdir():
        if p.is_file() and (p.suffix in ['.csv','.log'] or p.name in ['route','mode']):z.write(p)
with ZipFile('adaptive_experiment.zip') as z:assert z.testzip() is None
print('verified',len(rows))
PY
