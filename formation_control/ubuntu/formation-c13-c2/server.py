import sys,json,time,math,secrets,threading
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
root=Path(sys.argv[1])
lock=threading.Lock()
token=None
last=0
seq=-1
def states():
    try:
        a=[json.loads((root/f'state{i}').read_text()) for i in [1,2,3,4,5]]
        if all(time.monotonic()-r[0]<.55 for r in a):return a
    except (ValueError,OSError):pass
    return []
def stop():
    global token
    token=None
    (root/'drive').unlink(missing_ok=True)
def handle(a):
    global token,last,seq
    now=time.monotonic()
    cars=states()
    faults=[]
    for f in root.glob('halt[1-5]'):
        try:faults.append([f.name[-1],f.read_text()])
        except FileNotFoundError:pass
    latch=root/'latched'
    if now-last>.35 or not cars or faults or latch.exists():stop()
    op=a.get('op')
    if op=='stop':stop()
    elif op=='arm' and cars and not token and not faults:
        latch.unlink(missing_ok=True)
        if any(root.glob('halt[1-5]')):
            latch.touch()
            return dict(cars=[],active=False)
        token=secrets.token_hex(16);last=now;seq=-1
        return dict(key=token,cars=cars)
    elif op=='drive' and token and token==a.get('key') and int(a['seq'])>seq:
        x,y=float(a['turn']),float(a['go'])
        if not (-1<=x<=1 and 0<=y<=1):stop()
        else:
            seq=int(a['seq']);last=now
            f=root/'drive.tmp'
            f.write_text(json.dumps([now,.65*y,-math.radians(13)*x]))
            f.replace(root/'drive')
    return dict(faults=faults,latched=latch.exists(),cars=cars,active=bool(token and token==a.get('key')))
class Page(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def valid(self):return self.headers.get('Host')=='127.0.0.1:18762'
    def send(self,body,kind):
        self.send_response(200);self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(body)));self.end_headers()
        try:self.wfile.write(body)
        except OSError:pass
    def do_GET(self):
        if not self.valid() or self.path!='/':return self.send_error(404)
        self.send(Path('index.html').read_bytes(),'text/html')
    def do_POST(self):
        if not self.valid() or self.path!='/input' or self.headers.get('Origin')!='http://127.0.0.1:18762' or self.headers.get('X-Pad')!='1':return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<1024:raise ValueError
            a=json.loads(self.rfile.read(n))
            with lock:result=handle(a)
            self.send(json.dumps(result).encode(),'application/json')
        except (ValueError,TypeError,KeyError,AttributeError):self.send_error(400)
ThreadingHTTPServer(('127.0.0.1',18762),Page).serve_forever()
