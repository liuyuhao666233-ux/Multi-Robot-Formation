from pathlib import Path
import shutil
root=Path('../trio-fusion3012');root.mkdir()
shutil.copy(__file__,root/'setup.py')
for i in range(5):
 b=Path('../trio-noise3012')/str(i)
 d=root/str(i);d.mkdir()
 for n in ['plan.py','front.py','libRecorder.so','base.sdf','score.py','spawn.py','run.sh']:shutil.copy(b/n,d)
 src=(b/'drive.py').read_text().replace('lastfix=-1','lastfix=-1; P=0.; method=os.environ["METHOD"]').replace('            lastfix=int(t+1e-6)','''            P+=max(0,t-lastfix)*.0025**2 if lastfix>=0 else 0.
            gain=.2 if method=="B" else P/(P+sigma**2)
            P*=(1-gain)
            lastfix=int(t+1e-6)
            with open(sys.argv[1]+"/gain","a") as gf:print(t,gain,file=gf)''').replace('pos[j][k]=err+','measured=err+').replace('        for i,p in enumerate(pub):','                    pos[j][k]+=gain*(measured-pos[j][k])\n        for i,p in enumerate(pub):')
 assert 'P=0.' in src
 (d/'drive.py').write_text(src)
 (d/'batch').write_text((b/'batch').read_text().replace('for CM in 0.5 1 2 5; do','export CM=2\nfor METHOD in B C; do\n export METHOD').replace('echo "$CM"','echo "$METHOD"').replace('echo "$CM $DX','echo "$METHOD $DX'))
shutil.copy('../trio-noise3012/launch',root/'launch')