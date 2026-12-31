import math
class FrontOdom:
    # Read only virtual wheel encoders. Never use model position.
    def __init__(self,path):
        self.f=open(path,'rb')
        self.last=None
        self.distance=[0.,0.,0.]
        self.queued=None
    def update(self,now):
        while True:
            if self.queued is None:
                pos=self.f.tell()
                line=self.f.readline()
                if not line.endswith(b'\n'):
                    self.f.seek(pos)
                    break
                self.queued=list(map(float,line.split(b',')))
            row=self.queued
            if row[0]>now+1e-6:break
            self.queued=None
            if self.last is not None:
                assert 0 < row[0]-self.last[0] < .025
                for i in range(3):
                    j=3+6*i
                    self.distance[i]+=.065*.5*sum((row[k]-self.last[k])*math.cos(.5*(row[k+2]+self.last[k+2])) for k in (j,j+1))
            self.last=row
        if self.last is None or now-self.last[0]>.025:
            raise RuntimeError('stale wheel encoder')
        return tuple(self.distance)
