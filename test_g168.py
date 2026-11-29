import unittest
from g168_demo import *
class TestG168(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=load('g168_branches.json')['rows'];cls.r=load('g168_repair.json')['rows'];cls.f=load('g168_factor.json')['rows'];cls.known=certified();cls.sel=selected()
    def test_selection(self):self.assertEqual(len(self.sel),6);self.assertEqual([x['label'] for x in self.sel],[x['label'] for x in self.z])
    def test_branch_replay(self):
        for x,z in zip(self.sel,self.z):branch_replay(x,z,self.known)
    def test_repairs_and_bridges(self):
        for r in self.r:repair_replay(r,self.known)
    def test_factorization(self):
        for x,f in zip(self.sel,self.f):self.assertEqual(norm(audit(x)),f)
    def test_caps(self):
        for r in self.r:
            self.assertEqual([x['length'] for x in r['repair']],[5,9,13]);self.assertEqual([x['complete'] for x in r['repair']],[True,False,False]);self.assertFalse(any(x['witness'] for x in r['repair']))
    def test_daughters(self):
        for z in self.z:
            self.assertEqual(len(z['certified_hits']),1);self.assertEqual(sum(s['stop']=='cycle' for s in z['segments']),1);self.assertFalse(z['ancestral_matches']);self.assertFalse(z['unexplored_paths'])
if __name__=='__main__':unittest.main()
