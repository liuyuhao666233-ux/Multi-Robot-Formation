import socket, struct, time, math, os, json
PACKET=struct.Struct("!4sBQd")
class Link:
    def __init__(self,i,addresses,base):
        self.i=i
        self.addresses=addresses
        self.base=base
        self.seq=0
        self.last=-1
        self.sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.sock.bind((addresses[i-1],base+i))
        self.sock.setblocking(False)
        self.last_send=-1
    def send(self,v):
        now=time.monotonic()
        if self.i>=len(self.addresses) or now-self.last_send<.049:return
        if not math.isfinite(v) or abs(v)>2:return
        self.seq+=1
        try:
            self.sock.sendto(PACKET.pack(b"FRM1",self.i,self.seq,v),(self.addresses[self.i],self.base+self.i+1))
        except OSError:return
        self.last_send=now
    def receive(self):
        latest=None
        for _ in range(64):
            try: raw,peer=self.sock.recvfrom(256)
            except BlockingIOError:break
            if self.i==1 or peer!=(self.addresses[self.i-2],self.base+self.i-1) or len(raw)!=PACKET.size:continue
            magic,sender,seq,v=PACKET.unpack(raw)
            if magic!=b"FRM1" or sender!=self.i-1 or seq<=self.last or not math.isfinite(v) or abs(v)>2:continue
            self.last=seq
            latest=v
        return latest
    def close(self):self.sock.close()
def configured(i):
    addresses=json.loads(os.getenv("UDP_PEERS",'["127.0.0.1","127.0.0.1","127.0.0.1","127.0.0.1","127.0.0.1"]'))
    return Link(i,addresses,int(os.getenv("UDP_BASE","24100")))
