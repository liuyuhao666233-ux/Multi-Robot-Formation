import os
from collections import deque
class Fault:
    def __init__(self,seed):
        self.delay=float(os.environ['DELAY'])
        self.queue=deque()
        self.sent=self.dropped=0
    def send(self,t,v):
        self.sent+=1
        self.queue.append((t+self.delay,v))
    def poll(self,t):
        v=None
        while self.queue and self.queue[0][0]<=t+1e-9:v=self.queue.popleft()[1]
        return v
