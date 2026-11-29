import unittest
from g199_math_audit import *

class G199Tests(unittest.TestCase):
    def test_all_six_rule_quota_arithmetic(self):
        self.assertEqual(quota_audit(),read('g199_math_audit.json')['quota'])
    def test_epsilon_cannot_appear_from_zero(self):
        self.assertFalse(quotas6((2,2,0),(2,1,1),12))
        self.assertIn((0,0,0,0,1,0),quotas6((1,1,1),(0,1,2),1))
    def test_all_six_rule_native_controls(self):
        a=read('g199_audit.json')['controls'];self.assertEqual(len(a),52)
        self.assertTrue(all(sum(q[i] for r in a for q in r['hits'])>0 for i in range(6)))
        for r in a[-4:]:
            A,T=ready(r['initial']),ready(r['target']);rows=solve6(A,T,r['depth'],3000,3000,3000);self.assertEqual(sorted(tuple(x['frontier']['quota']) for x in rows if x['status']=='hit'),[tuple(q) for q in r['hits']]);self.assertFalse(any(x['status']=='capped' for x in rows))
    def test_matched_graft_and_density(self):
        z=read('g199_screen.json');self.assertEqual(len({canon(ready(r['initial'])) for r in z['rows']}),192)
        for a,b in zip(z['rows'][::2],z['rows'][1::2]):
            self.assertEqual(a['pair'],b['pair']);sa,sb=species(ready(a['initial'])),species(ready(b['initial']));self.assertIn(tuple(y-x for x,y in zip(sa,sb)),((1,0,1),(0,1,1)))
        self.assertEqual(density(),read('g199_math_audit.json')['density'])
    def test_cone_union_independent(self):
        self.assertEqual(independent_union(),read('g199_math_audit.json')['union'])
    def test_deep_recovery_status(self):
        z=read('g199_recovery_24.json');a=read('g199_refine.json');closed={(r['index'],r['step'],tuple(r['quota'])) for r in a['rows'] if r['cut']['status']=='bounded_negative'};self.assertEqual(len(z['rows']),11);self.assertEqual(len(closed),5)
        self.assertEqual(sum(len(r['rows']) for r in z['rows']),602)
        for r in z['rows']:
            self.assertEqual({tuple(x['frontier']['quota']) for x in r['rows']},set(quotas6(species(ready(r['A'])),species(ready(r['P'])),24)))
            for x in r['rows']:
                self.assertTrue(x['status']=='negative' or (r['index'],r['step'],tuple(x['frontier']['quota'])) in closed)

if __name__=='__main__':unittest.main()
