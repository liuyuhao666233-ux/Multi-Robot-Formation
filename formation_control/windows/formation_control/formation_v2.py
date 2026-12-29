"""V2 staged formation and predictive speed guard; simulation only."""
from formation_core import Pose, rotate, wrap, clamp, target, separation, interpolate, TRIANGLE, COLUMN, LINE, SPAWNS
import math
ZERO=((0.,0.),(0.,0.))
# Move rear follower out before moving it forward; avoid cutting the leader slot.
REAR_OUT=((-1.20,0.),(-2.40,-1.20))
BOTH_OUT=((-1.20,1.20),(-2.40,-1.20))
TRI_BACK=((-1.20,0.85),(-2.40,-0.85))
GUARD=0.90
SOFT=1.08
def schedule(t):
    if t<10: return "triangle_straight",.22,0.,TRIANGLE,ZERO
    if t<20: return "triangle_turn",.18,.13,TRIANGLE,ZERO
    if t<32:
        o,r=interpolate(TRIANGLE,TRI_BACK,t-20,12)
        return "to_column",.18,0.,o,r
    if t<44:
        o,r=interpolate(TRI_BACK,COLUMN,t-32,12)
        return "to_column",.16,0.,o,r
    if t<54: return "column",.20,0.,COLUMN,ZERO
    if t<66:
        o,r=interpolate(COLUMN,BOTH_OUT,t-54,12)
        return "to_line",.16,0.,o,r
    if t<88:
        o,r=interpolate(BOTH_OUT,LINE,t-66,22)
        return "to_line",.12,0.,o,r
    if t<100: return "line",.20,0.,LINE,ZERO
    return "done",0.,0.,LINE,ZERO

def follow(leader, follower, offset, rate, v, w):
    g=target(leader,offset)
    rx,ry=rotate(v-w*offset[1]+rate[0], w*offset[0]+rate[1],leader.yaw)
    ux=rx+0.95*(g.x-follower.x)
    uy=ry+0.95*(g.y-follower.y)
    speed=math.hypot(ux,uy)
    heading=math.atan2(uy,ux) if speed>.035 else leader.yaw
    e=wrap(heading-follower.yaw)
    return clamp(speed*max(0.,math.cos(e)),0.,.45),clamp(2.6*e,-1.1,1.1)

def projected(p,c,t):
    # use commanded yaw as conservative approximate arc, not a safety proof
    v,w=c
    if abs(w)<1e-6:return Pose(p.x+v*t*math.cos(p.yaw),p.y+v*t*math.sin(p.yaw),p.yaw)
    return Pose(p.x+v/w*(math.sin(p.yaw+w*t)-math.sin(p.yaw)),
                p.y-v/w*(math.cos(p.yaw+w*t)-math.cos(p.yaw)),wrap(p.yaw+w*t))

def predicted_min(poses,commands):
    return min(separation([projected(p,c,t) for p,c in zip(poses,commands)]) for t in (0.,.2,.4,.6,.8,1.))

def guard(poses, commands):
    d=predicted_min(poses,commands)
    if d>=SOFT:return commands,1.,d
    # reduce common linear speed; permit steering. Sample all candidate scalings.
    for scale in (.75,.5,.25,0.):
        cs=[(v*scale,w) for v,w in commands]
        if predicted_min(poses,cs)>=min(SOFT,separation(poses)-.002):
            return cs,scale,d
    return [(0.,0.)]*3,0.,d
