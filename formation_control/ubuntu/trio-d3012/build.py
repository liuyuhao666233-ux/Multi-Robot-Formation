from pathlib import Path
import shutil
root=Path('../trio-d3012');root.mkdir()
shutil.copy(__file__,root/'build.py')
shutil.copy('launch',root)
src=Path('0/drive.py').read_text()
src=src.replace('sensor=None;',"""old={}
coef=(.012523-.28138j,-.020489+.258862j,-.01879-.043435j,-.001066-.00005257j,.003812-.00002921j,.028082+.100616j,-.106805+.004924j)
sensor=None;""").replace('.0025**2','(.0025 if method=="D" else .0006)**2')
a=src.index('            pos[i][0]+=')
b=src.index('            a,v,w=',a)
src=src[:a]+"""            row=sensor.last[1+i*6:7+i*6]
            steer=(row[4]+row[5])/2
            ph,ps,left,right=old.get(i,(h,steer,row[0],row[1]))
            dl=.065*(row[0]-left);dr=.065*(row[1]-right)
            old[i]=(h,steer,row[0],row[1])
            step=ds[i]-prevdist[i]
            turn=step*m.tan(steer)/L
            features=(m.remainder(h-ph,2*m.pi),turn,steer-ps,step,abs(turn),dr-dl,step-(dr+dl)/2)
            delta=(step+sum(c*x for c,x in zip(coef,features)))*complex(m.cos(h),m.sin(h))
            pos[i][0]+=delta.real
            pos[i][1]+=delta.imag
"""+src[b:]
assert 'old={}' in src and 'else .0006' in src
for i in range(5):
 d=root/str(i);d.mkdir()
 for n in ['plan.py','front.py','libRecorder.so','base.sdf','score.py','spawn.py','run.sh']:shutil.copy(Path(str(i))/n,d)
 (d/'drive.py').write_text(src)
 (d/'batch').write_text(Path(str(i)+'/batch').read_text().replace('B C','D E'))
