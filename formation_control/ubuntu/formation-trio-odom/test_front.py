import math,tempfile,unittest
from pathlib import Path
from front import FrontOdom

def line(t,q,a):
    return ','.join(map(str,[t]+[0,0,q,q,a,a]*3))+'\n'

class EncoderTest(unittest.TestCase):
    def test_projection_reverse_future_and_stale(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'w'
            f.write_text(line(0,0,.4)+line(.01,1,.4)+line(.02,0,.4))
            sensor=FrontOdom(f)
            self.addCleanup(sensor.f.close)
            self.assertEqual(sensor.update(0),(0.,)*3)
            for x in sensor.update(.01):
                self.assertAlmostEqual(x,.065*math.cos(.4))
            self.assertEqual(sensor.update(.02),(0.,)*3)
            with self.assertRaises(RuntimeError):sensor.update(.1)

if __name__=='__main__':unittest.main()
