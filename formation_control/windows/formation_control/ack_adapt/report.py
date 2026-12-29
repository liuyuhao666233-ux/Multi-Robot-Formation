from pathlib import Path
import csv,math,json,sys
def read(f):
 with f.open() as h:return [list(map(float,r)) for r in csv.reader(h) if r and r[0]!='stamp']
def calc(d):
 name=(d/'route').read_text().strip();mode=(d/'mode').read_text().strip()
 c=[read(d/f'{i}.csv') for i in range(1,4)]
 end=dict(corner=29,circle=29,eight=47,random=35)[name]
 assert all(a[-1][0]>end+5.7 and abs(a[-1][5])<.02 for a in c)
 t=c[0][0][1]-c[0][0][0];r=read(d/'truth.csv')
 assert r[-1][0]>t+end+5
 for p in r:p[0]-=t
 def point(u):return min(r,key=lambda p:abs(p[0]-u))
 def turn(a,b):
    y=[p[4] for p in r if a<=p[0]<=b]
    return round(math.degrees(sum(math.remainder(v-u,2*math.pi) for u,v in zip(y,y[1:]))),1)
 times=dict(corner=[4,11,18,26],circle=[4,22],eight=[4,22,40],random=[4,29])[name]
 turns=[turn(a,b) for a,b in zip(times,times[1:])]
 valid=[p for p in r if 5<=p[0]<=end+4]
 if mode=='adaptive':
    from bisect import bisect_left
    ts=[v[0] for v in c[2]]
    for v in r:v.extend(c[2][min(len(ts)-1,bisect_left(ts,v[0]))][-2:])
 peak=[]
 for i in (5,8):
    # Only past samples within 10 seconds; prevents jumping to another lap.
    peak.append(max(min(math.dist(p[i:i+2],q[2:4]) for q in r if 0<=p[0]-q[0]<=10) for p in valid))
 gaps=[abs(math.dist(p[i:i+2],p[i-3:i-1])-1.5) for p in valid for i in (5,8)]
 assert all(sum(math.dist(p[i:i+2],q[i:i+2]) for p,q in zip(r,r[1:]))>12 for i in (2,5,8))
 row=[name,mode,d.name,*[round(v,4) for v in (*peak,max(gaps),min(p[1] for p in valid))],str(turns)]
 print(*row,flush=True)
 return row,[[round(v,4) for v in p] for p in r[::3]]
out=[]
for d in sorted(Path('.').glob('run.??????')):
 try:out.append(calc(d))
 except (AssertionError,IndexError,FileNotFoundError,ValueError): print('incomplete',d)
with open('metrics.csv','w') as f:
 w=csv.writer(f);w.writerow('route mode run C2_peak_m C3_peak_m gap_peak_m min_pair_m yaw_change_deg'.split());w.writerows(a for a,b in out)
if Path('view.htm').exists():Path('routes.html').write_text(Path('view.htm').read_text().replace('DATASET',json.dumps(out)))
