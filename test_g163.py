import unittest
from g163_demo import *
class TestG163(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=load('g163_controls.json');cls.rep=load('g163_repair.json')
    def test_complete_replay(self):self.assertEqual(demo()['controls']['roots'],24)
    def test_birth_pattern(self):
        u=Universe(capacity=32,fuel=32);a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0));u.connect((a,1),(a,2));u.connect((b,1),(b,2));self.assertEqual(len(blocks(u)),0);u.rewrite(a,b);self.assertEqual(len(blocks(u)),1);self.assertEqual(len(block_agents(u)),4)
    def test_inherited_motifs(self):
        for r in load('g162_controls.json')['rows']:
            for t in r['trials']:
                v,o=observe(clone(r['root']),t['trace']);self.assertEqual(v.state(),t['final']);self.assertEqual(o['newborn_consumed'],0)
    def test_scaffolds(self):
        self.assertTrue(all(len(r['scaffold'])==14 and r['parent_inactive']==r['remainder_inactive'] for r in self.z['rows']))
    def test_mixed_age(self):
        self.assertEqual({(r['old_daughter'],r['new_daughter']) for r in self.z['rows']},{(14,0),(12,4),(11,7)})
        self.assertEqual(sum(r['observed']['newborn_consumed']>0 for r in self.z['rows']),8)
    def test_birth_bound(self):
        for r in self.z['rows']:self.assertGreater(r['required_newborn'],r['observed']['newborn_consumed'])
    def test_repair_accounting(self):
        self.assertEqual(sum(r['stats']['motif_excluded_budgets'] for r in self.rep['rows']),12);self.assertEqual(self.rep['totals'].get('returns',0),0)
if __name__=='__main__':unittest.main()
