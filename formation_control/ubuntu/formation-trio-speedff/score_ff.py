from score import read,errors
from pathlib import Path
import statistics as st
for d in sorted(Path('.').glob('run.*')):
 if not (d/'meta.csv').exists(): continue
 dx,shape,mode=(d/'meta.csv').read_text().strip().split(',')
 rows,hz=read(d); ee=[100*e for r in rows for e in errors(r,float(dx))[:2]]
 print(shape,mode,d,'Hz',round(hz,1),'mean_cm',round(st.mean(ee),3),'max_cm',round(max(ee),3))
