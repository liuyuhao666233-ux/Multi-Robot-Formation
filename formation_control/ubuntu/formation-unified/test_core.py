import unittest
from core import Controller
from adapters import twist_values
from hardware_interface import HardwareAdapter, DriveCommand
class Tests(unittest.TestCase):
    def test_stop(self):
        c=Controller()
        self.assertEqual(c.step(1,(0,0,0,0,1,0),None,-1,0,0,False,.65,.1,.27,1.5,True),(0.,0.,0))
    def test_leader(self):
        c=Controller()
        v,b,d=c.step(1,(0,0,0,0,1,0),None,-1,0,0,True,.65,0,.27,1.5,True)
        self.assertAlmostEqual(v,.03)
        self.assertEqual(b,0)
    def test_follower(self):
        c=Controller()
        v,b,d=c.step(2,(0,0,0,0,1,0),(1.5,0,0,0),1,0,0,True,0,0,.27,1.5,True)
        self.assertEqual((v,b,d),(0.,0.,1.5))
    def test_invalid(self):
        self.assertEqual(twist_values(float("nan"),0,.36),(0.,0.))
    def test_hardware_disabled(self):
        with self.assertRaises(NotImplementedError):
            HardwareAdapter().execute(DriveCommand(0,0))
if __name__=="__main__": unittest.main()
