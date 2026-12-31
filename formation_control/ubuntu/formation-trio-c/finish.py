import subprocess,csv,sys
from pathlib import Path
runs=sorted(p for p in Path('.').glob('run.??????') if (p/'group').exists())
for d in runs:
    ev=list(csv.reader(open(d/'events.csv')))
    assert len(ev)==8 and len(set(r[0] for r in ev))==4 and max(abs(float(r[1])) for r in ev)<.05
    print(d,(d/'group').read_text().strip(),ev[-1][0],flush=True)
subprocess.run(['python3','verify.py',*runs],check=True)
subprocess.run(['python3','measure.py','../formation-trio-b/run.g2jSxn','../formation-trio-b/run.q8xEvm',*runs],check=True)
