from events import rows,Path,math,csv
import bisect
with open('peaks.csv','w') as f:
    w=csv.writer(f)
    w.writerow('seed prediction follower gap_peak_time_s gap_cm signed_error_cm'.split())
    for d in sorted(Path('.').glob('run.??????')):
        if not (d/'config').exists():continue
        guard,seed=(d/'config').read_text().split()
        car=rows(d/'1.csv')
        if car[-1][-1]<40.7:continue
        t0=car[0][1]-car[0][0]
        elapsed=[a[0] for a in car]
        ref=[a[-1] for a in car]
        world=rows(d/'truth.csv')
        candidates=[(math.dist(p[k:k+2],p[k-3:k-1]),p[0]-t0,i) for p in world if 5<=ref[min(len(ref)-1,bisect.bisect_left(elapsed,p[0]-t0))]<=39 for i,k in [(2,5),(3,8)]]
        g,t,i=max(candidates,key=lambda x:abs(x[0]-1.5))
        a=[seed,guard,i,round(t,3),round(100*g,3),round(100*g-150,3)]
        print(*a)
        w.writerow(a)
