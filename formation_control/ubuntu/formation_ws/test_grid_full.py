import unittest
from shared_grid_full import *
class TestFullGrid(unittest.TestCase):
    def test_free_ray(self):
        g=FullGrid();g.observe_beams(Pose(0,0,0),[(3.,0.,False)],1)
        self.assertFalse(g.hits);self.assertIn(cell(3,0),g.free)
    def test_hit_priority(self):
        g=FullGrid();g.observe_beams(Pose(0,0,0),[(2.,0.,True)],1)
        g.observe_beams(Pose(0,0,0),[(3.,0.,False)],2)
        self.assertIn(cell(2,0),g.hits);self.assertIn(cell(2,0),g.blocked())
    def test_world_transform(self):
        g=FullGrid();g.observe_beams(Pose(1,2,math.pi/2),[(1.,0.,True)],3)
        self.assertIn(cell(1,3),g.hits);self.assertEqual(g.sources,{3})
if __name__=="__main__":unittest.main()
