import unittest,json
from pathlib import Path
from g150_demo import replay,guard_replay,load
class G150(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=load('g150_compartment.json')['rows'];cls.p=load('g150_pump.json')['rows'];cls.r=load('g150_release.json')['rows'];cls.g=load('g150_guarded.json')['rows'];cls.i={r['seed']:r for r in load('g150_identity.json')['rows']};cls.core=next(c for c in load('g136_cores.json')['rows'] if c['id']=='264')
    def test_census(self):
        self.assertEqual(len(self.c),142);zero=[r for r in self.c if not r['gain']];self.assertEqual(len(zero),56);self.assertTrue(all(r['scc']==1 and r['components']==1 and not r['wire_dead'] and r['cross_births']==0 for r in zero))
    def test_wire_deletion(self):
        rr=[r for r in self.c if 'deletions' in r];self.assertEqual(sum(r['deletions']['cases'] for r in rr),2919);self.assertTrue(all(all(x['blocked'] is not None for x in r['deletions']['outcomes']) for r in rr))
    def test_pumps(self):
        self.assertEqual(len(self.p),86);self.assertTrue(all(r['final']-r['initial']==16*r['gain'] for r in self.p))
    def test_controls(self):
        c=load('g150_controls.json')['rows'];self.assertEqual(len(c),15);self.assertTrue(all(r['scc']==2 and r['components']==2 and r['gain']==0 and r['cross_births']==0 for r in c));self.assertEqual(sum(r['independent_steps'] for r in c),7680)
    def test_color(self):
        c=load('g150_color.json')['rows'];self.assertEqual(len(c),71);self.assertTrue(all(r['cross_wires']==0 for r in c))
    def test_release(self):
        self.assertEqual(len(self.r),36)
        for r in self.r: self.assertTrue(replay(r,self.i[r['seed']],self.core)['exact_replay'])
    def test_native_guard(self):
        self.assertEqual(len(self.g),54)
        for r in self.g:self.assertEqual(guard_replay(r)['guard_steps'],r['guard_steps'])
if __name__=='__main__':unittest.main()
