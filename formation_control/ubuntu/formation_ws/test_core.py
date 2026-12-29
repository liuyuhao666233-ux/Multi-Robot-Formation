"""Deterministic kinematic smoke test. Not Gazebo physics validation."""
import math, unittest
from formation_core import *

class TestFormation(unittest.TestCase):
    def test_frame(self):
        p=relative_to_world(Pose(10,11,math.pi/2),Pose(10,10,math.pi/2),Pose(-1,2,0))
        self.assertAlmostEqual(p.x,0); self.assertAlmostEqual(p.y,2)
    def test_stationary(self):
        a=Pose(0,0,0); b=target(a,TRIANGLE[0])
        self.assertEqual(follow(a,b,TRIANGLE[0],(0,0),0,0),(0.,0.))
    def test_turn(self):
        a=Pose(0,0,0)
        cs=[follow(a,target(a,o),o,(0,0),.22,.13) for o in TRIANGLE]
        self.assertLess(cs[0][0],cs[1][0])
    def test_transitions(self):
        for i in range(640):
            _,_,_,o,_=schedule(i/10)
            self.assertGreater(separation([Pose(0,0,0),*[Pose(*p,0) for p in o]]),MIN_SEPARATION)
    def test_kinematic_demo(self):
        dt=.025; poses=list(SPAWNS); min_d=10; max_error=0
        for i in range(int(64/dt)):
            phase,v,w,o,r=schedule(i*dt)
            cmds=[(v,w)]+[follow(poses[0],p,off,rate,v,w) for p,off,rate in zip(poses[1:],o,r)]
            poses=[Pose(p.x+dt*c[0]*math.cos(p.yaw),p.y+dt*c[0]*math.sin(p.yaw),wrap(p.yaw+dt*c[1])) for p,c in zip(poses,cmds)]
            min_d=min(min_d,separation(poses))
            max_error=max(max_error,*[math.hypot(p.x-g.x,p.y-g.y) for p,g in zip(poses[1:],[target(poses[0],off) for off in o])])
        print(f"kinematic-only: min separation={min_d:.3f} m, max center error={max_error:.3f} m")
        self.assertGreater(min_d,MIN_SEPARATION); self.assertLess(max_error,.50)

if __name__=="__main__": unittest.main()
