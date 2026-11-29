import unittest
from g187_audit import *

class G187(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=read('g187_coupling.json')['rows'];cls.audit=read('g187_audit.json')
    def test_counts(self):
        self.assertEqual(len(self.rows),12);self.assertEqual(sum(len(r['outputs']) for r in self.rows),34)
        self.assertEqual(sum(len(r['trace']) for r in self.rows),23481)
    def test_resource_equations(self):
        for r in self.rows:
            n=len(r['target']['agents']);k=2**r['depth'];m=r['receivers'];E=sum(s=='epsilon' for a,s in r['target']['agents']);c=39*n//2-1
            self.assertEqual(len(r['initial']['agents']),13*n+2*k+36*n*m)
            self.assertEqual(len(r['trace']),(2*k-m)*c+2*k+m*(32*n+E-1))
    def test_small_replay(self):
        for r in self.rows[:3]:verify_coupling(r)
    def test_continuation(self):
        for r,a in zip(self.rows[:3],self.audit['continuations'][:3]):
            u=Universe.from_state(r['final'])
            for p in a['trace']:u.rewrite(*p)
            self.assertEqual(u.state(),a['final']);self.assertEqual(a['daughter_steps'],128*len(r['outputs']))
            self.assertTrue(mapping(Universe.from_state(r['baseline']),component(u,set(a['parent']))))
    def test_sterile_cycle_controls(self):
        self.assertEqual(len(self.audit['sterile']),19)
        r=read('g186_transducer.json')['rows'][0];self.assertEqual(sterile(r,187300),self.audit['sterile'][0])
    def test_junction_orientation(self):
        D=Universe.from_state(self.rows[0]['target']);ref=build(D,187001,False)
        self.assertIsNone(coupling(D,1,1,2,ref));self.assertIsNotNone(coupling(D,1,1,1,ref))
if __name__=='__main__':unittest.main()
