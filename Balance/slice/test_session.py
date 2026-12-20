"""Exercise the actual browser capture function on two simulated online clients."""
import copy
import json
import subprocess
import unittest
from pathlib import Path
from session import analyze


class TestSession(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        code = """
const {match,join,step,floorAt,heroes}=require('./Web/world')
const fs=require('node:fs'), vm=require('node:vm')
const w=match(5,false,[0,1])
const ids=[join(w,3,0),join(w,7,1)]
const clients=ids.map((id,i)=>{
 const c=vm.createContext({id,online:true,ackMs:0,floorAt,heroes,$:()=>({})})
 vm.runInContext(fs.readFileSync('./Web/replay.js','utf8'),c)
 return c
})
for(let i=0;i<=240;i++){
 if(i)step(w,{},1/60)
 if(i%3===0)clients.forEach((c,index)=>{
  c.ackMs=index?45:25
  c.capture(w)
 })
}
console.log(JSON.stringify(clients.map(c=>vm.runInContext('tape',c))))
"""
        cls.traces = json.loads(subprocess.check_output(['node','-e',code],
                                  cwd=Path(__file__).resolve().parents[2]))

    def setUp(self):
        self.a, self.b = copy.deepcopy(self.traces)

    def test_duplicates(self):
        self.a['frames'].append(self.a['frames'][-1])
        self.a['key']='private-canary'
        result=analyze([self.a,self.b,self.b])
        self.assertNotIn('private-canary', json.dumps(result))
        self.assertEqual(result['uniqueTicks'],21)
        self.assertEqual(result['rawFrames'],64)
        self.assertEqual(result['duplicateLocalSamples'],21)
        self.assertEqual(result['withinExportDuplicates'],1)
        self.assertEqual(result['sharedFrames'],42)
        self.assertEqual(result['observedSeconds'],4)
        west,east=result['teams'].values()
        self.assertEqual(west['roles']['Tank']['humanSlotSeconds'],4)
        self.assertEqual(east['roles']['DPS']['humanSlotSeconds'],4)
        self.assertEqual(east['botSlotSeconds'],16)
        self.assertEqual(east['sampledAckMs'],dict(n=20,mean=45,p90=45))

    def test_recovery(self):
        for record in [self.a,self.b]:
            for i,f in enumerate(record['frames']):
                p=f['players'][0]
                p['dead']=i in (1,2,4,5,10,11,12)
                p['x']=0 if i==8 else 12
                p['y']=0
            del record['frames'][13:17]
        result=analyze([self.a,self.b])
        tank=result['teams']['West']['roles']['Tank']
        self.assertEqual(result['skippedSeconds'],1)
        self.assertEqual(tank['humanDeaths'],3)
        self.assertEqual(tank['missedReturns'],1)
        self.assertEqual(tank['censoredReturns'],1)
        self.assertEqual(tank['deathToRingSeconds'],dict(n=1,mean=.8,p90=.8))
        self.assertEqual(tank['respawnSeconds']['n'],2)

    def test_conflicts(self):
        self.b['frames'][3]['score'][0]=7
        with self.assertRaisesRegex(ValueError,'conflicting world'):
            analyze([self.a,self.b],True)
        with self.assertRaisesRegex(ValueError,'different local'):
            analyze([self.a,self.a])
        self.b['online']=False
        with self.assertRaisesRegex(ValueError,'online 5v5'):
            analyze([self.a,self.b])

    def test_offset(self):
        self.a['frames']=self.a['frames'][::2]
        self.b['frames']=self.b['frames'][1::2]
        with self.assertRaisesRegex(ValueError,'insufficient matching'):
            analyze([self.a,self.b])
        self.assertEqual(analyze([self.a,self.b],True)['uniqueTicks'],21)
        self.a['frames'][1]['score'][0]=15
        with self.assertRaisesRegex(ValueError,'inconsistent score'):
            analyze([self.a,self.b],True)

    def test_round_identity(self):
        key='154b44a3-b34a-4cc6-ac01-5da49445243a'
        self.a['roundId']=self.b['roundId']=key
        self.a['frames']=self.a['frames'][::2]
        self.b['frames']=self.b['frames'][1::2]
        result=analyze([self.a,self.b])
        self.assertEqual(result['alignment'],'round ID')
        self.assertNotIn(key,json.dumps(result))
        for other in [None, key[:-1]+'b']:
            self.b['roundId']=other
            with self.assertRaisesRegex(ValueError,'identifiers disagree'):
                analyze([self.a,self.b],True)

    def test_regroup(self):
        for record in (self.a,self.b):
            for i,f in enumerate(record['frames']):
                for slot in [0,2,4]:
                    f['players'][slot]['dead']=i in [2,3,4,17,18]
                f['count'][0]=3 if i==9 else 0
        west=analyze([self.a,self.b])['teams']['West']
        self.assertEqual(west['regroupIncludingBots'],
                         dict(breaks=2,censored=1,seconds=dict(n=1,mean=1.4,p90=1.4)))

    def test_handoff(self):
        for record in (self.a,self.b):
            record['frames']=record['frames'][5:]
        self.a['frames']=self.a['frames'][:8]
        for f in self.b['frames'][8:]:
            f['players'][0]['human']=False
        result=analyze([self.a,self.b])
        self.assertEqual(result['firstSecond'],1)
        self.assertEqual(result['teams']['West']['humanSlotSeconds'],1.6)
        self.assertEqual(result['teams']['East']['humanSlotSeconds'],3)


if __name__=='__main__':
    unittest.main()
