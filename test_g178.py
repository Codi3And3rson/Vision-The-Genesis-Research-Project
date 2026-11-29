import unittest
from g178_demo import *
class FixedPointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load('g178_results.json')['rows'];cls.targeted=load('g178_targeted.json')['rows'];cls.evidence=load('g178_audit.json')
    def test_fixed_targets(self):
        states,_=phase_states();D=clone(states[31]);seen=set()
        for r in self.rows:
            P=clone(r['root']);T=clone(r['target']);self.assertEqual(canon(product(P,D)[0]),canon(T));self.assertEqual(quota(P,T,r['K']),tuple(r['q']));self.assertNotIn(canon(P),seen);seen.add(canon(P));self.assertEqual(len(components(P)),1)
    def test_fresh_roots(self):
        for r in self.rows[4:]:
            u,q,k=ledger_trace(clone(r['seed_root']),r['seed_trace']);self.assertEqual(u.state(),r['root']);self.assertEqual(q,(3,0,0));self.assertEqual(k,0)
    def test_exact_exclusions(self):
        for r in self.rows:
            P=clone(r['root']);T=clone(r['target']);z=Constraints(P,T,r['K']).solve(P,T,r['K'],2000);self.assertEqual(norm(z),r['endpoint']);self.assertTrue(z['complete']);self.assertFalse(z['witness'])
    def test_bounded_search_scope(self):
        for r,t in zip(self.rows,self.targeted):
            for z in list(r['policies'].values())+[t['result']]:
                self.assertTrue(z['forward_complete']);self.assertFalse(z['complete']);self.assertEqual(z['backward_layers'][-1],0);self.assertFalse(z['witnesses'])
    def test_bounds_and_controls(self):
        self.assertEqual(norm(bound_audit()),self.evidence)
    def test_exact_local_motif_generator(self):
        self.assertEqual(audit(),load('g178_motif_audit.json'))
    def test_targeted_search_improvement(self):
        old=[len(r['policies']['guided']['backward_layers']) for r in self.rows];new=[len(r['result']['backward_layers']) for r in self.targeted];self.assertEqual(sum(b>a for a,b in zip(old,new)),6);self.assertTrue(all(b>=a for a,b in zip(old,new)))
if __name__=='__main__':unittest.main()
