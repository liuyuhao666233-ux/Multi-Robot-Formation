import unittest,math
from formation_core import Pose
from formation_guard_latched import PredictiveStop
class TestLatched(unittest.TestCase):
    def test_approach_hold_and_clear(self):
        g=PredictiveStop()
        p=[Pose(0,0,0),Pose(1.5,0,math.pi),Pose(0,3,0)]
        c=[(.25,0),(.25,0),(0,0)]
        self.assertEqual(g.step(p,c)[1],0)
        self.assertTrue(g.latched)
        for _ in range(4):self.assertEqual(g.step(p,[(0.,0.)]*3)[1],0)
        self.assertEqual(g.step(p,[(0.,0.)]*3)[1],1)
    def test_noise_near_threshold(self):
        g=PredictiveStop()
        p=[Pose(0,0,0),Pose(1.10,0,0),Pose(0,3,0)]
        g.step(p,[(0.,0.)]*3)
        p[1]=Pose(1.16,0,0)
        for _ in range(20):self.assertEqual(g.step(p,[(0.,0.)]*3)[1],0)
if __name__=="__main__":unittest.main()
