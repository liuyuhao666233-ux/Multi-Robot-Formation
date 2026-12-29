"""V6 local-only web front end for the proven V5 ROS/Gazebo controller."""
import argparse, json, math, queue, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import rclpy
from formation_node_grid_full import Convoy
from formation_core import target, TRIANGLE, wrap, separation
from formation_v2 import guard
from convoy_core import GAP, goto, tracking, obstacle_guard
from shared_grid import (RES, XMIN, YMIN, NX, NY, Path as Route, cell, xy,
                         clear_segment, astar, simplify, smooth, plan)
PORT=8765
GOAL_LIMIT=(7.8,10.5,-2.0,2.0)
def valid_goal(x,y):
    return all(math.isfinite(z) for z in (x,y)) and GOAL_LIMIT[0]<=x<=GOAL_LIMIT[1] and GOAL_LIMIT[2]<=y<=GOAL_LIMIT[3]
def web_plan(grid,origin,goal,mode):
    """Forward goals only: straight +x staging tails preserve V5 assembly geometry."""
    if not valid_goal(*goal):raise ValueError("Goal outside supported region")
    blocked=grid.blocked()
    a=(origin.x,origin.y)
    # All stationary assembly and restoration translations must fit inflated map.
    def sweep(base,offset_pairs):
        return all(clear_segment((base[0]+p[0],base[1]+p[1]),(base[0]+q[0],base[1]+q[1]),blocked) for p,q in offset_pairs)
    direct=abs(goal[1]-a[1])<.08 and clear_segment(a,goal,blocked)
    tri=direct and all(clear_segment((a[0]+dx,a[1]+dy),(goal[0]+dx,goal[1]+dy),blocked) for dx,dy in TRIANGLE)
    if mode=="triangle" and not tri:raise ValueError("Triangle unavailable: select auto or column")
    if tri and mode!="column":return Route([a,goal]),"triangle",blocked
    initial=[(TRIANGLE[1],(-2*GAP,-.85)),(TRIANGLE[0],(-GAP,0)),((-2*GAP,-.85),(-2*GAP,0))]
    final=[((-GAP,0),TRIANGLE[0]),((-2*GAP,0),TRIANGLE[1])]
    if not sweep(a,initial) or not sweep(goal,final):raise ValueError("Unsafe assembly/restoration area")
    if direct:return Route([a,goal]),"column",blocked
    entry=(max(a[0]+.5,.5),a[1]);end=(goal[0]-3.4,goal[1])
    if end[0]<=entry[0] or not clear_segment(a,entry,blocked) or not clear_segment(end,goal,blocked):
        raise ValueError("Unsafe staging tail")
    cells=astar(cell(*entry),cell(*end),blocked,grid.free)
    middle=smooth(simplify([entry]+[xy(c) for c in cells]+[end],blocked),blocked)
    result=[a]+middle+[goal]
    if not all(clear_segment(p,q,blocked) for p,q in zip(result,result[1:])):raise ValueError("Path verification failed")
    return Route(result),"column",blocked

class WebConvoy(Convoy):
    def __init__(self,log):
        super().__init__(log)
        self.goal=(9.6,0.); self.mode="auto"; self.status="waiting"; self.message="Waiting for sensor streams"
        self.commands=queue.Queue(maxsize=16);self.lock=threading.Lock();self.snapshot={}
        self.heartbeat=time.monotonic(); self.active_t=0.;self.raw_t=None;self.map_stamp=-1.;self.telemetry_wall=0.
        self.cmds=[(0.,0.)]*3;self.errors=[0.]*3;self.scale=1.;self.blocked=False;self.shutdown=False
        self.trails=[[] for _ in range(3)];self.map_data={};self.plan_data=[];self.sensors_ok=False;self.active_wall=0.
    def send(self,cs):
        super().send(cs);self.cmds=list(cs)
    def fail(self,msg):
        self.get_logger().error(msg);self.stop();self.failed=True;self.status="fault";self.message=str(msg);self.hold=None
    def action(self,data):
        action=data.get("action")
        if action=="estop":
            self.stop();self.status="stopped";self.message="Emergency stop latched; restart simulation to reset";self.hold=None;return
        if action=="shutdown":
            if self.status in ("running","paused"):raise ValueError("Stop the mission first")
            self.stop();self.shutdown=True;return
        if action=="start":
            if self.status!="ready" or not self.sensors_ok:raise ValueError("Sensors not ready or mission already started")
            x,y=float(data["x"]),float(data["y"]);mode=data.get("mode","auto")
            if mode not in ("auto","triangle","column") or not valid_goal(x,y):raise ValueError("Invalid goal or formation")
            route,choice,blocked=web_plan(self.grid,self.poses[0],(x,y),mode)
            self.goal=(x,y);self.mode=mode;self.origin=self.poses[0];self.route=route;self.formation_choice=choice
            self.plan_data=list(route.points);self.grid.save(self.map_path)
            self.map_path.with_name("route.json").write_text(json.dumps(dict(points=route.points,formation=choice,blocked=sorted(blocked),length=route.length)))
            self.s=0.;self.active_t=0.;self.active_wall=0.;self.hold=None;self.status="running";self.message="Mission started"
            self.change("triangle_travel" if choice=="triangle" else "rear_back",0.)
            return
        if action=="pause":
            if self.status!="running":raise ValueError("Mission is not running")
            self.stop();self.status="paused";self.message="Paused";self.hold=None;return
        if action=="resume":
            if self.status!="paused" or not self.sensors_ok:raise ValueError("Cannot resume")
            self.status="running";self.message="Resumed";self.hold=None;return
        raise ValueError("Unknown action")
    def poll_commands(self):
        while True:
            try:data,event,result=self.commands.get_nowait()
            except queue.Empty:return
            if event.is_set():continue
            try:self.action(data);result.update(ok=True,message=self.message)
            except (ValueError,KeyError,TypeError) as e:result.update(ok=False,message=str(e))
            event.set()
    def update_snapshot(self,now,force=False):
        if not force and now-self.telemetry_wall<.2:return
        self.telemetry_wall=now
        cars=[]
        for i,p in enumerate(self.poses):
            if p is None:continue
            v,w=self.cmds[i];trail=self.trails[i]
            if not trail or math.dist(trail[-1],(p.x,p.y))>.04:
                trail.append((round(p.x,3),round(p.y,3)))
                if len(trail)>1600:del trail[:100]
            cars.append(dict(id=i+1,x=p.x,y=p.y,yaw=p.yaw,v=v,w=w,error=self.errors[i],trail=list(trail)))
        snap=dict(status=self.status,phase=self.state,message=self.message,ready=self.sensors_ok,
                  formation=self.formation_choice,goal=self.goal,route=self.plan_data,
                  length=self.route.length if self.route else 0.,progress=self.s,elapsed=self.active_t,
                  min_separation=separation(self.poses) if all(self.poses) else None,
                  guard_scale=self.scale,scan_stop=self.blocked,cars=cars,map=self.map_data,scene=self.scene)
        with self.lock:self.snapshot=snap
    def step(self):
        now=time.monotonic()
        stale=(any(p is None for p in self.poses+self.points) or any(now-x>.65 for x in self.ow+self.iw+self.fix_wall+self.scan_wall) or max(self.ot)-min(self.ot)>.25 or any(abs(a-b)>.25 for a,b in zip(self.ot,self.it)) or any(abs(a-b)>.35 for a,b in zip(self.ot,self.scan_t)))
        self.sensors_ok=not stale
        raw=self.ot[0]
        dt=0. if self.raw_t is None else max(0.,min(.10,raw-self.raw_t))
        self.raw_t=raw
        if stale:
            self.stop()
            if self.status in ("running","paused") or (self.status=="waiting" and now-self.started>25):self.fail("Missing/stale sensor stream")
        else:
            ps=self.poses
            if raw-self.map_stamp>=.5 or not self.map_data:
                for i in range(3):self.grid.observe_beams(ps[i],self.beams[i],i+1)
                self.map_stamp=raw
                self.map_data=dict(res=RES,origin=[XMIN,YMIN],shape=[NX,NY],hits=sorted(self.grid.hits),free=sorted(self.grid.free-self.grid.hits),sources=sorted(self.grid.sources))
            if self.status=="waiting" and self.map_data and now-self.started>1.5:
                self.status="ready";self.message="Select goal and start"
            if separation(ps)<.90 and self.status not in ("stopped","fault","done"):self.fail("Estimated separation guard")
        self.poll_commands()
        with self.lock:heartbeat=self.heartbeat
        if self.status=="running" and now-heartbeat>3:
            self.stop();self.status="paused";self.message="Browser heartbeat lost; paused";self.hold=None
        if stale or self.status!="running":
            self.stop();self.update_snapshot(now);return
        self.active_t+=dt;t=self.active_t;ps=self.poses;d=separation(ps)
        if t>180:self.fail("Mission timeout");self.update_snapshot(now,True);return
        g0=self.origin
        front=target(g0,(-GAP,0.));rear=target(g0,(-2*GAP,0.))
        rear_side=target(g0,(-2*GAP,-.85))
        tri1=target(g0,TRIANGLE[0]);tri2=target(g0,TRIANGLE[1])
        speed=0.
        if self.state=="rear_back":gs=[g0,tri1,rear_side]
        elif self.state=="front_center":gs=[g0,front,rear_side]
        elif self.state=="rear_center":gs=[g0,front,rear]
        elif self.state=="triangle_travel":
            ref=self.route.at(self.s);gs=[ref]+[target(ref,o) for o in TRIANGLE]
            if max(math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs))<.18 and self.s<self.route.length:
                self.s=min(self.route.length,self.s+.28*dt);speed=.28 if self.s<self.route.length else 0.
            ref=self.route.at(self.s);gs=[ref]+[target(ref,o) for o in TRIANGLE]
        elif self.state=="convoy":
            gs=[self.route.at(self.s-i*GAP) for i in range(3)]
            es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs)]
            if max(es)<.18 and self.s<self.route.length:
                self.s=min(self.route.length,self.s+.25*dt);speed=.25 if self.s<self.route.length else 0.
            gs=[self.route.at(self.s-i*GAP) for i in range(3)]
        else:
            end=self.route.at(self.route.length)
            if self.state=="restore_front":gs=[end,target(end,TRIANGLE[0]),self.route.at(self.route.length-2*GAP)]
            else:gs=[end,target(end,TRIANGLE[0]),target(end,TRIANGLE[1])]
        es=[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(ps,gs)];self.errors=es
        if self.state in ("convoy","triangle_travel") and self.s<self.route.length:cs=[tracking(p,g,speed) for p,g in zip(ps,gs)]
        else:cs=[goto(p,g) for p,g in zip(ps,gs)]
        if self.state in ("rear_back","front_center","rear_center","restore_front","restore_rear"):
            moving=1 if self.state in ("front_center","restore_front") else 2
            cs=[c if i==moving else (0.,0.) for i,c in enumerate(cs)]
            ready=es[moving]<.11 and abs(wrap(ps[moving].yaw-gs[moving].yaw))<.14
        else:ready=self.s>=self.route.length and max(es)<.11 and all(abs(wrap(p.yaw-g.yaw))<.15 for p,g in zip(ps,gs))
        if ready:
            if self.hold is None:self.hold=t
            if t-self.hold>=1.:
                ns={"rear_back":"front_center","front_center":"rear_center","rear_center":"convoy","triangle_travel":"done","convoy":"restore_front","restore_front":"restore_rear","restore_rear":"done"}[self.state]
                self.change(ns,t);self.stop()
                if ns=="done":
                    self.grid.save(self.map_path.with_name("shared_map_latest.json"));self.status="done";self.message="Mission complete"
                self.update_snapshot(now,True);return
        else:self.hold=None
        cs,scale,pred=guard(ps,cs);blocked=any(obstacle_guard(p,c,pts) for p,c,pts in zip(ps,cs,self.points))
        if blocked:cs=[(0.,0.)]*3
        self.scale=scale;self.blocked=blocked;self.send(cs)
        self.csv.writerow([t,self.ot[0],self.state,d,self.s,scale,int(blocked),*es]+[z for p,c in zip(ps,cs) for z in (p.x,p.y,p.yaw,*c)]);self.file.flush()
        self.update_snapshot(now)

def serve(node,port):
    allowed={f"127.0.0.1:{port}",f"localhost:{port}"}
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*_):pass
        def reply(self,obj,code=200,typ="application/json"):
            b=json.dumps(obj,allow_nan=False).encode() if typ=="application/json" else obj
            self.send_response(code);self.send_header("Content-Type",typ);self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(b)
        def valid(self):
            return self.headers.get("Host") in allowed
        def do_GET(self):
            if not self.valid():return self.reply({"error":"Local access only"},403)
            if self.path=="/":return self.reply(Path(__file__).with_name("formation_web.html").read_bytes(),typ="text/html; charset=utf-8")
            if self.path=="/api/state":
                with node.lock:
                    node.heartbeat=time.monotonic();s=node.snapshot
                return self.reply(s)
            self.reply({"error":"Not found"},404)
        def do_POST(self):
            if not self.valid() or self.headers.get("X-Formation-Control")!="local" or self.headers.get("Origin") not in (None,f"http://127.0.0.1:{port}",f"http://localhost:{port}"):return self.reply({"ok":False,"message":"Local control only"},403)
            if self.path!="/api/action":return self.reply({"ok":False,"message":"Not found"},404)
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=2048:raise ValueError("Invalid request size")
                data=json.loads(self.rfile.read(n))
                if not isinstance(data,dict):raise ValueError("Invalid request")
                event=threading.Event();result={}
                node.commands.put_nowait((data,event,result))
                if not event.wait(2):event.set();return self.reply({"ok":False,"message":"Controller not responding"},503)
                return self.reply(result,200 if result.get("ok") else 409)
            except (ValueError,queue.Full):return self.reply({"ok":False,"message":"Invalid or busy request"},400)
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--log",required=True);ap.add_argument("--port",type=int,default=PORT);ap.add_argument("--scene",default="multi");a=ap.parse_args()
    rclpy.init();n=WebConvoy(a.log);n.scene=a.scene
    http=serve(n,a.port);thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
    print(f"Web server http://127.0.0.1:{a.port}",flush=True)
    try:
        while rclpy.ok() and not n.shutdown:rclpy.spin_once(n,timeout_sec=.1)
    except KeyboardInterrupt:pass
    finally:
        for _ in range(6):n.stop();time.sleep(.05)
        http.shutdown();http.server_close();n.file.close();n.destroy_node();rclpy.shutdown()
if __name__=="__main__":main()
