import csv,sys
from pathlib import Path
def verify(rows,end):
    import math
    assert rows and all(len(r) == 7 and all(math.isfinite(x) for x in r) for r in rows)
    t = [r[0] for r in rows]
    dt = [b - a for a,b in zip(t,t[1:])]
    assert abs(t[0])<.02 and t[-1]>=end-.1 and all(0<v<.031 for v in dt)
    for i in range(1,4):
        vals=[r[i] for r in rows]
        assert all(b-a>=-.001 for a,b in zip(vals,vals[1:]))
    return (len(t)-1)/(t[-1]-t[0]),max(dt)
for arg in sys.argv[1:]:
    p=Path(arg)
    if not (p/'group').exists():continue
    mode=(p/'group').read_text().strip()
    with (p/'signals.csv').open() as f:rows=[list(map(float,r)) for r in csv.reader(f)]
    print(arg,mode,verify(rows,26 if mode.startswith('L') else 54))
