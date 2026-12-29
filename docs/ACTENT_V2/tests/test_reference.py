import unittest
from spec.reference_algorithms import position,inverse,score,allocate,calibration
class TestReference(unittest.TestCase):
    def test_grid(self):
        for w,h in [(320,240),(1024,768),(1,1)]:
            for u in range(13):
                for i in range(1,8):
                    x,y=position(u,i,w,h)
                    self.assertTrue(0<x<w and 0<y<h)
                    self.assertEqual(inverse(x,y,w,h),(u,i))
    def test_zero(self): self.assertLess(score(7,0),score(7,None))
    def test_risk(self): self.assertGreater(score(4,6,-60),score(4,6,60))
    def test_capacity(self): self.assertEqual(allocate([('a',90),('b',None),('c',30),('d',50)],100),(['c','d'],0))
    def test_calibration(self):
        self.assertEqual(calibration([(10,20)]*4),1)
        self.assertEqual(calibration([(10,20)]*5),2)
    def test_invalid(self):
        with self.assertRaises(ValueError): inverse(0,0,0,1)
        with self.assertRaises(ValueError): score(8)
if __name__=='__main__': unittest.main()
