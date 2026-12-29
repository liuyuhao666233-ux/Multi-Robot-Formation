"""Pure planar formation control (simulation prototype)."""
import math
from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class Pose:
    x: float
    y: float
    yaw: float

TRIANGLE = ((-1.20, 0.85), (-1.20, -0.85))
COLUMN = ((-1.20, 0.0), (-2.40, 0.0))
LINE = ((0.0, 1.20), (0.0, -1.20))
SPAWNS = (Pose(0, 0, 0), Pose(*TRIANGLE[0], 0), Pose(*TRIANGLE[1], 0))
LOOKAHEAD = 0.24
MIN_SEPARATION = 0.58

def rotate(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return c*x-s*y, s*x+c*y

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))

def relative_to_world(raw, initial, spawn):
    x, y = rotate(raw.x-initial.x, raw.y-initial.y, spawn.yaw-initial.yaw)
    return Pose(spawn.x+x, spawn.y+y, wrap(spawn.yaw+raw.yaw-initial.yaw))

def target(leader, offset):
    x, y = rotate(*offset, leader.yaw)
    return Pose(leader.x+x, leader.y+y, leader.yaw)

def follow(leader, follower, offset, offset_rate, v_lead, w_lead):
    # Feedback linearization at a point in front of the nonholonomic robot.
    ox, oy = offset
    gx, gy = rotate(ox+LOOKAHEAD, oy, leader.yaw)
    fx, fy = rotate(LOOKAHEAD, 0, follower.yaw)
    rx, ry = rotate(v_lead-w_lead*oy+offset_rate[0],
                    w_lead*(ox+LOOKAHEAD)+offset_rate[1], leader.yaw)
    ux = rx + 1.15*(leader.x+gx-follower.x-fx)
    uy = ry + 1.15*(leader.y+gy-follower.y-fy)
    v, lateral = rotate(ux, uy, -follower.yaw)
    return clamp(v, -0.35, 0.50), clamp(lateral/LOOKAHEAD, -1.1, 1.1)

def interpolate(a, b, t, duration):
    z = clamp(t/duration, 0, 1)
    q = z*z*(3-2*z)
    dq = 6*z*(1-z)/duration
    return tuple((x+(u-x)*q, y+(v-y)*q) for (x,y),(u,v) in zip(a,b)), tuple(((u-x)*dq,(v-y)*dq) for (x,y),(u,v) in zip(a,b))

def schedule(t):
    zero = ((0.,0.), (0.,0.))
    if t < 10:
        return "triangle_straight", 0.22, 0., TRIANGLE, zero
    if t < 20:
        return "triangle_turn", 0.20, 0.13, TRIANGLE, zero
    if t < 32:
        o, r = interpolate(TRIANGLE, COLUMN, t-20, 12)
        return "to_column", 0.16, 0., o, r
    if t < 40:
        return "column", 0.20, 0., COLUMN, zero
    if t < 54:
        o, r = interpolate(COLUMN, LINE, t-40, 14)
        return "to_line", 0.12, 0., o, r
    if t < 64:
        return "line", 0.20, 0., LINE, zero
    return "done", 0., 0., LINE, zero

def separation(poses):
    return min(math.hypot(a.x-b.x, a.y-b.y) for i,a in enumerate(poses) for b in poses[i+1:])
