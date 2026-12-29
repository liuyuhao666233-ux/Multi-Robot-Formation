import unittest,math
from shared_grid import *
class TestGrid(unittest.TestCase):
    def test_merge(self):
        g=Grid();g.observe(Pose(0,0,0),[(2,0)],1);g.observe(Pose(0,1,0),[(2,-1)],2)
        self.assertEqual(g.sources,{1,2});self.assertEqual(len(g.hits),1)
        self.assertIn(cell(1,0),g.free)
    def test_open(self):
        p,kind,b=plan(Grid(),Pose(0,0,0))
        self.assertEqual(kind,"triangle");self.assertAlmostEqual(p.length,9.6)
    def test_corridor(self):
        g=Grid()
        for i in range(25):
            for y in (-1.05,1.05):g.hits.add(cell(2.3+i*.15,y))
        p,kind,b=plan(g,Pose(0,0,0))
        self.assertEqual(kind,"column");self.assertAlmostEqual(p.length,9.6)
    def test_detour(self):
        g=Grid();g.hits.add(cell(2.7,0));g.hits.add(cell(4.8,1.3))
        p,kind,b=plan(g,Pose(0,0,0))
        self.assertEqual(kind,"column");self.assertGreater(p.length,9.6)
        self.assertTrue(all(clear_segment(a,b_,b) for a,b_ in zip(p.points,p.points[1:])))
    def test_blocked_goal(self):
        g=Grid();g.hits.add(cell(9.6,0))
        with self.assertRaises(ValueError):plan(g,Pose(0,0,0))
if __name__=="__main__":unittest.main()
