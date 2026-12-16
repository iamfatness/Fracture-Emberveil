import unittest
from replay import summarize


class TestReplay(unittest.TestCase):
    def test_recovery(self):
        frames=[dict(time=i,score=[0,0],players=[dict(h=0,human=True,x=x,y=0,dead=dead)])
                for i,(dead,x) in enumerate([(False,0),(True,0),(False,12),(False,0),(True,0)])]
        replay=dict(localSlot=0,frames=frames,n=5,radius=5,forge=False)
        result=summarize(replay)
        self.assertEqual(result['deaths'],2)
        self.assertEqual(result['returnSeconds'],dict(n=1,mean=2,p90=2))
        frames[-1]['players'][0]['human']=False
        with self.assertRaises(ValueError):
            summarize(replay)


if __name__=='__main__':
    unittest.main()
