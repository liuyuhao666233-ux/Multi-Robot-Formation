from plan import *
import math,sys,csv,statistics as st,json,base64,zlib
from pathlib import Path
def errors(r, dx):
    _, x1, y1, h1, x2, y2, h2, x3, y3, h3 = r
    c, s = math.cos(h1), math.sin(h1)
    u2, v2 = c*(x2-x1) + s*(y2-y1), s*(x1-x2) + c*(y2-y1)
    u3, v3 = c*(x3-x1) + s*(y3-y1), s*(x1-x3) + c*(y3-y1)
    return math.hypot(u2-dx, v2-.9), math.hypot(u3-dx, v3+.9), min(math.hypot(x1-x2, y1-y2), math.hypot(x1-x3, y1-y3), math.hypot(x2-x3, y2-y3))
def read(d):
    with open(d/'clock.csv') as f:c=[list(map(float,r)) for r in csv.reader(f)]
    t0=c[0][1]-c[0][0]
    with open(d/'truth.csv') as f:
        next(f)
        rows=[[float(r[0])-t0,*map(float,r[2:])] for r in csv.reader(f) if 0<=float(r[0])-t0<T]
    assert len(rows)>=3799 and c[-1][0]>37.95
    return rows,len(c)/T
if __name__=='__main__':
 for d in sorted(Path('.').glob('run.??????')):
    if not (d/'dx').exists():continue
    dx=float((d/'dx').read_text());rows,hz=read(d)
    result=[errors(r,dx) for r in rows]
    e=[100*x for r in result for x in r[:2]]
    print(d,dx,hz,*[round(x,4) for x in (st.mean(e),max(e),max(e[400:3600]),max(e[4000:7200]),min(r[2] for r in result),m.degrees(rows[1900][3]),m.degrees(rows[-1][3]))])
    if str(d) in sys.argv:
        print('BEGIN'+base64.b64encode(zlib.compress(json.dumps([[round(x*1000) for x in r] for r in rows[::10]]).encode())).decode()+'END')
