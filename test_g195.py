import unittest
from g195_audit import *

class G195(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s=read('g195_screen.json');cls.z=read('g195_search.json');cls.a=read('g195_audit.json')
    def test_inherited_profiles(self):
        self.assertEqual(len(self.s['profiles']),112)
        self.assertTrue(all(p['first']['rule']=='delta-delta' and len(p['events'])==1 for p in self.s['profiles']))
    def test_extended(self):
        self.assertEqual(len(self.s['extended']),176)
        self.assertTrue(all(r['status']=='population_cap' for r in self.s['extended']))
        for r in self.s['extended'][::30]:replay_screen(r)
    def test_graft_novelty(self):
        old={canon(ready(r['initial'])) for r in read('g194_evidence.json')['screen']};new={canon(ready(r['initial'])) for r in self.s['grafts']}
        self.assertEqual(len(new),320);self.assertFalse(old&new)
    def test_capacity(self):
        rows=[r for r in self.s['grafts'] if r['lineage']];self.assertEqual(len(rows),17)
        for r in rows:
            c=r['lineage'];self.assertEqual(capacity_cert(replay_screen(r),c['certs'],c['trace'],c['final'])['capacity_two'],1)
        self.assertEqual(self.a['screen']['capacity_two'],129)
    def test_suffix_controls(self):
        self.assertEqual(len(self.z['controls']),2)
        for r in self.z['controls']:
            self.assertTrue(any(h['prefix']==0 and h['suffix']==3 for h in r['hits']))
            self.assertEqual(suffix_audit(r)['matches'],3)
    def test_adaptive_caps(self):
        self.assertEqual(len(self.z['searches']),8);self.assertEqual(len(self.z['adaptive']),2)
        for r in self.z['searches']+self.z['adaptive']:
            self.assertEqual(r['status'],'capped');self.assertFalse(r['hits']);self.assertGreater(r['forward']['omitted'],0)
        self.assertEqual(sum(x['states'] for x in self.a['suffixes']),1302)

if __name__=='__main__':unittest.main()
