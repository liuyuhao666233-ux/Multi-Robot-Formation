from score import *
for d in Path('.').glob('run.??????'):
 if not (d/'dx').exists():continue
 rows,hz=read(d)
 for t in (8,26):
    a,b=rows[t*100],rows[(t+3)*100]
    print(d,t,[round(sum(m.dist(q[j:j+2],p[j:j+2]) for q,p in zip(rows[t*100:(t+3)*100],rows[t*100+1:]))/3,3) for j in (1,4,7)])
