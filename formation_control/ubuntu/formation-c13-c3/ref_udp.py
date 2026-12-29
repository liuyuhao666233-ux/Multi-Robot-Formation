import socket,struct,time,math
from collections import deque
from reference import Reference
HEADER=struct.Struct("!4sQH")
POINT=struct.Struct("!Iddf")
class RefLink:
    def __init__(self,link):
        self.link=link;self.i=link.i;self.seq=0;self.last=-1;self.last_point=-1
        self.history=deque(maxlen=50);self.ref=Reference();self.fresh=-1;self.sent=-1
        self.sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind((link.addresses[self.i-1],link.base+100+self.i))
        self.sock.setblocking(False)
        # known initial spacing and common initial heading, not simulator truth
        for k in range(241):self.ref.add(-6+k*.025,0.,.65)
    def send(self,x,y,v):
        now=time.monotonic()
        if self.history and math.hypot(x-self.history[-1][1],y-self.history[-1][2])<.025:pass
        else:
            self.seq+=1;self.history.append((self.seq,x,y,v))
        if now-self.sent<.049:return
        raw=HEADER.pack(b"REF1",self.seq,len(self.history))+b"".join(POINT.pack(*p) for p in self.history)
        for j in range(2,len(self.link.addresses)+1):
            self.sock.sendto(raw,(self.link.addresses[j-1],self.link.base+100+j))
        self.sent=now
    def receive(self):
        for _ in range(64):
            try:raw,peer=self.sock.recvfrom(1400)
            except BlockingIOError:break
            if peer!=(self.link.addresses[0],self.link.base+101) or len(raw)<HEADER.size:continue
            magic,seq,n=HEADER.unpack_from(raw)
            if magic!=b"REF1" or seq<self.last or n>50 or len(raw)!=HEADER.size+n*POINT.size:continue
            pts=[POINT.unpack_from(raw,HEADER.size+k*POINT.size) for k in range(n)]
            if not all(math.isfinite(x) and math.isfinite(y) and math.isfinite(v) and 0<=v<=1.5 for _,x,y,v in pts):continue
            for k,x,y,v in pts:
                if k>self.last_point:self.ref.add(x,y,v);self.last_point=k
            self.last=seq;self.fresh=time.monotonic()
    def close(self):self.sock.close()
