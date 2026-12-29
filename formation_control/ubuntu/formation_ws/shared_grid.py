"""Shared scan grid, inflated A* and formation selection. Simulation prototype."""
import math,heapq,bisect
from formation_core import Pose,wrap,rotate,TRIANGLE
RES=.15
XMIN=-4.5; YMIN=-5.4; NX=111; NY=73
INFLATE=.85
def cell(x,y):return round((x-XMIN)/RES),round((y-YMIN)/RES)
def xy(c):return XMIN+c[0]*RES,YMIN+c[1]*RES
def inside(c):return 0<=c[0]<NX and 0<=c[1]<NY
def line(a,b):
    n=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1)
    return [(round(a[0]+(b[0]-a[0])*i/n),round(a[1]+(b[1]-a[1])*i/n)) for i in range(n+1)]
class Grid:
    def __init__(self):self.hits=set();self.free=set();self.sources=set()
    def observe(self,p,points,i):
        self.sources.add(i);a=cell(p.x,p.y)
        for x,y in points:
            dx,dy=rotate(x,y,p.yaw);b=cell(p.x+dx,p.y+dy)
            if inside(b):self.hits.add(b)
            self.free.update(c for c in line(a,b)[:-1] if inside(c))
    def blocked(self):
        n=math.ceil(INFLATE/RES)
        offsets=[(i,j) for i in range(-n,n+1) for j in range(-n,n+1) if math.hypot(i,j)*RES<=INFLATE]
        return {(x+i,y+j) for x,y in self.hits for i,j in offsets if inside((x+i,y+j))}
    def save(self,path):
        import json
        path.write_text(json.dumps(dict(res=RES,origin=[XMIN,YMIN],shape=[NX,NY],hits=sorted(self.hits),free=sorted(self.free-self.hits),sources=sorted(self.sources))))
def astar(start,goal,blocked,free):
    if start in blocked or goal in blocked:raise ValueError("Start or goal blocked")
    moves=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    q=[(0.,start)];g={start:0.};parent={};closed=set()
    while q:
        _,u=heapq.heappop(q)
        if u in closed:continue
        if u==goal:
            path=[u]
            while u!=start:u=parent[u];path.append(u)
            return path[::-1]
        closed.add(u)
        for dx,dy in moves:
            v=(u[0]+dx,u[1]+dy)
            if not inside(v) or v in blocked:continue
            if dx and dy and ((u[0]+dx,u[1]) in blocked or (u[0],u[1]+dy) in blocked):continue
            ng=g[u]+math.hypot(dx,dy)*(1. if v in free else 1.12)
            if ng<g.get(v,float("inf")):
                g[v]=ng;parent[v]=u;heapq.heappush(q,(ng+math.hypot(v[0]-goal[0],v[1]-goal[1]),v))
    raise ValueError("No grid path")
def clear_segment(a,b,blocked):
    # sample at 3cm, including endpoints
    n=max(1,math.ceil(math.dist(a,b)/.03))
    return all(inside(cell(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)) and cell(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) not in blocked for i in range(n+1))
def simplify(path,blocked):
    out=[path[0]];i=0
    while i<len(path)-1:
        j=len(path)-1
        while j>i+1 and not clear_segment(path[i],path[j],blocked):j-=1
        out.append(path[j]);i=j
    return out
def smooth(path,blocked):
    # Rounded corners via Chaikin, keeping start and end fixed. Reject if unsafe.
    p=path
    for _ in range(3):
        q=[p[0]]
        for a,b in zip(p,p[1:]):
            q += [(.75*a[0]+.25*b[0],.75*a[1]+.25*b[1]),(.25*a[0]+.75*b[0],.25*a[1]+.75*b[1])]
        q.append(p[-1])
        if all(clear_segment(a,b,blocked) for a,b in zip(q,q[1:])):p=q
        else:break
    return p
class Path:
    def __init__(self,points):
        self.points=[points[0]]
        for p in points[1:]:
            if math.dist(p,self.points[-1])>1e-6:self.points.append(p)
        self.ss=[0.]
        for a,b in zip(self.points,self.points[1:]):self.ss.append(self.ss[-1]+math.dist(a,b))
        self.length=self.ss[-1]
    def at(self,s):
        if s<0:return Pose(self.points[0][0]+s,self.points[0][1],0.)
        if s>=self.length:return Pose(*self.points[-1],0.)
        i=bisect.bisect_right(self.ss,s)
        a,b=self.points[i-1],self.points[i];q=(s-self.ss[i-1])/(self.ss[i]-self.ss[i-1])
        return Pose(a[0]+q*(b[0]-a[0]),a[1]+q*(b[1]-a[1]),math.atan2(b[1]-a[1],b[0]-a[0]))
def plan(grid,origin,goal=(9.6,0.)):
    blocked=grid.blocked();a=(origin.x,origin.y)
    # direct triangle sweep incl. both offsets; sufficient condition for maintaining triangle
    direct=clear_segment(a,goal,blocked)
    triangle=direct and all(clear_segment((a[0]+dx,a[1]+dy),(goal[0]+dx,goal[1]+dy),blocked) for dx,dy in TRIANGLE)
    if triangle:return Path([a,goal]),"triangle",blocked
    if direct:return Path([a,goal]),"column",blocked
    # retain straight approach and exit tails for safe stationary formation stages
    entry=(max(a[0]+.15,.15),a[1]);exit=(goal[0]-3.4,goal[1])
    if not clear_segment(a,entry,blocked) or not clear_segment(exit,goal,blocked):raise ValueError("Unsafe staging tail")
    cells=astar(cell(*entry),cell(*exit),blocked,grid.free)
    raw=[entry]+[xy(c) for c in cells]+[exit]
    p=smooth(simplify(raw,blocked),blocked)
    result=[a]+p+[goal]
    if not all(clear_segment(x,y,blocked) for x,y in zip(result,result[1:])):raise ValueError("Path verification failed")
    return Path(result),"column",blocked
