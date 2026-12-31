from pathlib import Path
for p in Path('/proc').glob('[0-9]*'):
 try:
    if (p/'cwd').resolve()==Path('3').resolve():print(p,(p/'comm').read_text().strip(),(p/'status').read_text().split('PPid:')[1].split()[0])
 except OSError:pass