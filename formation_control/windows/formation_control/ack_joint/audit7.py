from pathlib import Path
import csv,math,json,statistics,bisect
def read(f):
 with f.open() as h:return [list(map(float,r)) for r in csv.reader(h) if r and r[0]!='stamp']
def evaluate(d):
 name=(d/'route').read_text().strip();mode=(d/'mode').read_text().strip()
 cs=[read(d/f'{i}.csv') for i in range(1,4)]
 c=cs[0];t0=c[0][1]-c[0][0]
 ref=[q[-1] if mode=='joint' else q[0] for q in c]
 end=dict(corner=29,circle=29,eight=47,random=35)[name]
 assert ref[-1]>end+5.7 and all(abs(a[-1][5])<.02 and a[-1][0]>=c[-1][0]-.2 for a in cs)
 r=read(d/'truth.csv')
 for p in r:p[0]-=t0
 assert r[-1][0]>c[-1][0]-.25
 elapsed=[q[0] for q in c]
 for p in r:
    n=min(len(c)-1,bisect.bisect_left(elapsed,p[0]))
    p.extend([ref[n],c[n][5]])
 def turn(a,b):
    y=[p[4] for p in r if a<=p[11]<=b]
    return round(math.degrees(sum(math.remainder(v-u,math.tau) for u,v in zip(y,y[1:]))),1)
 times=dict(corner=[4,11,18,26],circle=[4,22],eight=[4,22,40],random=[4,29])[name]
 turns=[turn(a,b) for a,b in zip(times,times[1:])]
 valid=[p for p in r if 5<=p[11]<=end+4]
 tail=[min(math.dist(p[8:10],q[2:4]) for q in r if 0<=p[0]-q[0]<=10) for p in valid]
 gap=[abs(math.dist(p[i:i+2],p[i-3:i-1])-1.5) for p in valid for i in (5,8)]
 length=sum(math.dist(p[2:4],q[2:4]) for p,q in zip(r,r[1:]))
 stop=max(p[0] for p,q in zip(r,r[1:]) if any(math.dist(p[k:k+2],q[k:k+2])>.01*(q[0]-p[0]) for k in (2,5,8)))
 assert length>12 and stop<r[-1][0]-1
 row=[name,mode,d.name,*[round(v,4) for v in (statistics.mean(tail),max(tail),max(gap),statistics.mean(gap),length,stop,min(p[1] for p in valid))],str(turns)]
 print(*row,flush=True)
 return row,[[round(v,4) for v in p] for p in r[::3]]
out=[]
for d in sorted(Path('.').glob('run.??????')):
 try:out.append(evaluate(d))
 except (AssertionError,IndexError,FileNotFoundError,ValueError):print('excluded',d)
with open('metrics.csv','w') as f:
 w=csv.writer(f);w.writerow('route mode run tail_mean_m tail_peak_m gap_peak_m gap_mean_m leader_m last_motion_s min_pair_m turns_deg'.split());w.writerows(a for a,b in out)
if Path('view.htm').exists():Path('joint.html').write_text(Path('view.htm').read_text().replace('DATASET',json.dumps(out)))
