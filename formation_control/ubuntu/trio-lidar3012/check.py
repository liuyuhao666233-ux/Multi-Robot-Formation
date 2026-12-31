import csv,statistics as s,math
from pathlib import Path
for d in sorted(Path('.').glob('*/run.*')):
 if not (d/'ranges.csv').exists():continue
 z={}
 for row in csv.reader(open(d/'ranges.csv')):
    if float(row[0])>.98:break
    for i,v in enumerate(map(float,row[4:])):
        if math.isfinite(v):z.setdefault((row[1],i),[]).append(v)
 x=[s.stdev(t)*100 for t in z.values() if len(t)>=6]
 print(d,len(x),round(s.median(x),4) if x else None, next((v[:3] for v in z.values() if len(v)>6),[]))
