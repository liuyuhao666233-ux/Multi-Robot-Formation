"""V2 numerical checks: no Gazebo dependencies."""
import unittest, math
from formation_v2 import *
class TestV2(unittest.TestCase):
    def test_staged_slot_spacing(self):
        for i in range(1000):
            _,_,_,o,_=schedule(i/10)
            self.assertGreaterEqual(separation([Pose(0,0,0),*[Pose(*x,0) for x in o]]),1.10)
    def test_guard_clear(self):
        p=[Pose(0,0,0),Pose(-1.2,.85,0),Pose(-1.2,-.85,0)]
        c=[(.2,0)]*3
        self.assertEqual(guard(p,c)[1],1.)
    def test_guard_approaching(self):
        p=[Pose(0,0,0),Pose(1.2,0,math.pi),Pose(0,3,0)]
        c=[(.45,0),(.45,0),(0,0)]
        cs,scale,d=guard(p,c)
        self.assertLess(scale,1.)
        self.assertGreaterEqual(predicted_min(p,cs),min(SOFT,separation(p)-.002))
    def test_guard_stationary(self):
        p=[Pose(0,0,0),Pose(1.,0,0),Pose(0,3,0)]
        c=[(0,0)]*3
        self.assertGreaterEqual(predicted_min(p,guard(p,c)[0]),1.)
    def test_arc(self):
        p=projected(Pose(0,0,0),(1.,1.),math.pi/2)
        self.assertAlmostEqual(p.x,1.);self.assertAlmostEqual(p.y,1.)
if __name__=="__main__":unittest.main()
