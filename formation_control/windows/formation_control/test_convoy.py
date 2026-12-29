import unittest,math
from convoy_core import *
class TestConvoy(unittest.TestCase):
    def setUp(self):
        self.points=[(3-.4*math.cos(i/20),.4*math.sin(i/20)) for i in range(-30,31)]
    def test_route_clear(self):
        route,b=plan_from_scan(Pose(0,0,0),self.points)
        self.assertGreater(route.length,10)
        self.assertGreater(min(math.hypot(route.at(s/100).x-3,route.at(s/100).y) for s in range(int(route.length*100))),1.0)
        self.assertAlmostEqual(route.at(-GAP).x,-GAP)
    def test_scan_stop(self):
        self.assertTrue(obstacle_guard(Pose(0,0,0),(.3,0),[(.8,0)]))
        self.assertFalse(obstacle_guard(Pose(0,0,0),(.3,0),[(2,0)]))
    def test_missing_obstacle(self):
        with self.assertRaises(ValueError):plan_from_scan(Pose(0,0,0),[])
if __name__=="__main__":unittest.main()
