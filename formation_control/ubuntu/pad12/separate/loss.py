import json,time,urllib.request
from pathlib import Path
base='http://127.0.0.1:18763'
def send(op='status',**kw):
 req=urllib.request.Request(base+'/input',json.dumps(dict(op=op,**kw)).encode(),{'Origin':base,'X-Pad':'1'})
 return json.load(urllib.request.urlopen(req,timeout=2))
f=Path(Path('current').read_text().strip())/'simulate_loss'
def run(n):
 global seq
 for j in range(n):
    seq+=1
    r=send('drive',key=k,seq=seq,turn=0,go=.5)
    time.sleep(.05)
 return r
seq=0
try:
 k=send('arm')['key']
 r=run(55);print('moving',[round(c[5],3) for c in r['cars']])
 f.touch()
 r=run(40);print('timeout',r['faults'],r['active'],r['latched'])
 assert ['3','scan'] in r['faults'] and not r['active'] and r['latched']
 assert not send('arm').get('key')
 f.unlink()
 r=run(28);print('recovered',r['faults'],r['active'],r['latched'],[round(c[5],3) for c in r['cars']])
 assert not r['faults'] and not r['active'] and len(r['cars'])==5 and all(abs(c[5])<.01 for c in r['cars'])
 k=send('arm')['key'];r=run(20);print('manual rearm',r['active'],r['cars'][0][5]);assert r['active']
finally:
 f.unlink(missing_ok=True);send('stop')
