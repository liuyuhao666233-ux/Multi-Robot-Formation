from pathlib import Path
s=Path('original.py').read_text()
s=s.replace('        armed,speed,b=drive()', '''        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05
        prev_t=t
        armed,speed,b=drive()
        if i==1:
            last_b=globals().get('filtered',0.)
            rate=radians(60 if abs(b)<.001 else 38)
            filtered=last_b+clip(b-last_b,rate*dt) if armed else 0.
            b=filtered
        elif i>1:
            b=follow(d,a,v)[1]''').replace('        dt=min(.1,t-prev_t) if "prev_t" in locals() else .05\n        prev_t=t\n        speed=p','        speed=p')
Path('smooth.py').write_text(s)
s=s.replace('min(.80,.52+.48*kappa,max(.16,d-.69))','min(1.06,.80+.50*kappa,max(.16,d-.52))')
Path('car.py').write_text(s)
for f in ('original','smooth','car'):
    s=Path(f+'.py').read_text().replace('        armed,speed,b=drive()', '''        if t>=24:break
        turn=1 if 4<=t<7 or 10<=t<13 else -1 if 7<=t<10 or 13<=t<16 else 0
        armed,speed,b=True,.65 if t<21 else 0.,radians(13)*turn''').replace('        tmp=root/f"state','        print(t,p[4],p[3],b,sep=",",flush=True)\n        tmp=root/f"state')
    Path('eval_'+f+'.py').write_text(s)
s=Path('run.sh').read_text().replace('90 + $$ % 10','70 + $$ % 10').replace('python3 server.py "$out"','echo "$1" > "$out/type"\npython3 truth.py "$out/truth.csv"').replace('python3 car.py','python3 "eval_$1.py"').replace('>"$out/$i.log" 2>&1','>"$out/$i.csv" 2>"$out/$i.log"').replace('wait -n','for i in 1 2 3; do wait -n; done')
Path("eval.sh").write_text(s)
