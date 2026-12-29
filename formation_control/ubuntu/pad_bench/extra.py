from score import *
for d in Path('.').glob('run.*'):
    if not (d/'3.csv').exists():continue
    c=read(d/'3.csv')
    if not c:continue
    pos=read(d/'truth.csv')
    origin=c[0][1]-c[0][0]
    def turn(r,k):return math.degrees(sum(math.remainder(p[k]-q[k],math.tau) for p,q in zip(r[1:],r)))
    print((d/'type').read_text().strip(),round(c[-1][0],1),'gap',round(min(p[1] for p in pos),3),'first turn deg',round(turn([p for p in pos if 3<p[0]-origin<(8.5 if (d/'type').read_text().strip()=='extended' else 7.5)],4),2),'leader length', round(sum(math.dist(a[2:4],b[2:4]) for a,b in zip(pos,pos[1:])),3))
