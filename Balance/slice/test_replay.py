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


    def test_matchup_and_missing_returns(self):
        frames=[dict(time=i,score=[0,0],interactions=int(i>=3)+int(i>=5),
                     ackMs=i*10,players=[dict(h=0,t=1,human=True,x=x,y=0,dead=dead)])
                for i,(dead,x) in enumerate([(False,12),(True,12),(False,12),(True,11),
                                             (False,12),(False,0),(True,0)])]
        replay=dict(localSlot=0,frames=frames,n=5,radius=5,forge=False,plans=[0,1],online=True)
        result=summarize(replay)
        self.assertEqual(result['missedReturns'],1)
        self.assertEqual(result['censoredReturns'],1)
        self.assertEqual(result['deathToContactSeconds'],dict(n=2,mean=2,p90=2))
        self.assertEqual(result['ackMs'],dict(n=6,mean=35,p90=60))
        self.assertEqual(result['plans'],['Brawl','Dive'])
        self.assertIsNone(result['victory'])
        replay['online']=False
        frames[-1]['score']=[0,100]
        self.assertIsNone(summarize(replay)['ackMs'])
        self.assertTrue(summarize(replay)['victory'])

if __name__=='__main__':
    unittest.main()
