from pathlib import Path
import subprocess,sys,os
root=Path.cwd()
i=int(sys.argv[1])
os.chdir(str(i))
for p in Path('/proc').glob('[0-9]*'):
 try: cwd=(p/'cwd').resolve()
 except OSError: continue
 if p.name!=str(os.getpid()) and cwd==Path.cwd() and (p/'comm').read_text().strip() in ('bash','ruby','ign','python3','timeout'):
    print(p,(p/'comm').read_text());sys.exit(1)
for cm in ('0.5','1','2','5'):
 for dx in ('-1.5','0'):
    if any(f.read_text().strip()==cm and (f.parent/'dx').read_text().strip()==dx for f in Path('.').glob('run.*/mode')):continue
    if Path('current').exists() and not (Path(Path('current').read_text().strip())/'mode').exists():
        d=Path(Path('current').read_text().strip())
        assert len((d/'clock.csv').read_text().splitlines())==3800
    else:
        subprocess.run(['python3','spawn.py',dx],check=True)
        subprocess.run(['timeout','-k','6','165','bash','run.sh'],env=dict(os.environ,DX=dx,CM=cm,SEED=str(30120+i)),check=True)
        d=Path(Path('current').read_text().strip())
    (d/'dx').write_text(dx);(d/'mode').write_text(cm)
    print(cm,dx,d,flush=True)