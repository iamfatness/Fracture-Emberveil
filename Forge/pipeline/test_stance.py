import math
import unittest
from stance import stance_offsets


class ContactTest(unittest.TestCase):
    def test_planted_or_airborne(self):
        for track in ([(-i,0,9) for i in range(20)],[(0,0,26)]*20):
            self.assertEqual(stance_offsets([track,track],(1,0)),[(0,0)]*20)

    def test_drift_and_endpoints(self):
        feet=[[(0,0,9 if i<12 else 24) for i in range(40)],[(0,0,24)]*40]
        result=stance_offsets(feet,(2,-2))
        self.assertEqual(result[0],result[-1])
        self.assertLess(max(math.hypot(*v) for v in result),8)
        self.assertLess(result[10][0],0)
        self.assertGreater(result[10][1],0)
        self.assertEqual(result,stance_offsets(feet[::-1],(2,-2)))

    def test_invalid(self):
        for bad in ([],[[],[]],[[(0,0,9)]*4,[(0,0,9)]*3],[[(float("nan"),0,9)]*4]*2):
            with self.assertRaises(ValueError):
                stance_offsets(bad,(1,0))


if __name__=="__main__":
    unittest.main()
