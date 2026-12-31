from pathlib import Path
import shutil
root=Path('../trio-noise3012')
root.mkdir()
shutil.copy(__file__,root/'setup.py')
src=Path('drive.py').read_text().replace('sensor=None;',"""import random
rng=random.Random(int(os.environ['SEED']))
sigma=float(os.environ['CM'])/100
noise=open(sys.argv[1]+'/noise.csv','w',buffering=1)
sensor=None;""").replace('                    pos[j][k]=pos[0][k]+','''                    err=rng.gauss(0,sigma)
                    print(t,j,k,err,sep=',',file=noise)
                    pos[j][k]=err+pos[0][k]+''')
assert 'err=rng' in src
for i in range(5):
 d=root/str(i);d.mkdir()
 for f in ['libRecorder.so','base.sdf','spawn.py','score.py','front.py','plan.py']:shutil.copy(f,d)
 (d/'drive.py').write_text(src)
 (d/'run.sh').write_text(Path('run.sh').read_text().replace('DOMAIN_ID=95','DOMAIN_ID='+str(101+i)))
 (d/'batch').write_text(f"""set -e
export SEED={30120+i}
for CM in 0.5 1 2 5; do
 export CM
 for DX in -1.5 0; do
 export DX
 python3 spawn.py "$DX"
 timeout -k 6 165 bash run.sh
 out=$(cat current)
 echo "$DX" > "$out/dx"
 echo "$CM" > "$out/mode"
 echo "$CM $DX $out"
 done
done
""")
(root/'launch').write_text('for i in 0 1 2 3 4; do (cd $i && bash batch >log 2>&1) & done; wait\n')