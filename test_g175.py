import unittest
from g175_research import *
class G175(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=load('g174_design.json')['rows'];cls.r=load('g175_results.json')['rows'];cls.e=load('g175_evaluate.json')['rows'];cls.D=clone(phase_states()[0][31])
    def test_heldout(self):
        self.assertEqual(sum(len(r['heldout']) for r in self.r),33)
        for a,r in zip(self.a,self.r):self.assertEqual(set(b['index'] for b in r['heldout']),set(range(8))-set(a['selected']))
    def test_endpoint_status(self):
        ss=[b['endpoint'] for r in self.r for b in r['heldout']+r['new']]+[t['endpoint'] for r in self.e for b in r['extra'] for t in b['tests']]
        self.assertEqual(len(ss),105);self.assertTrue(all(outcome(s)=='negative' for s in ss))
    def test_native_phases(self):
        seen=set()
        for a,r in zip(self.a,self.r):
            for b in r['new']:
                u=clone(a['candidates'][b['parent']]['root'])
                for p in b['trace']:u.rewrite(*p);self.assertEqual(len(components(u)),1)
                self.assertEqual(u.state(),b['root']);seen.add(canon(u))
        self.assertEqual(len(seen),18)
    def test_minimal_control(self):
        a,r=self.a[0],self.r[0];b=r['training'][0];P=clone(a['candidates'][b['index']]['root']);T,_=product(P,self.D);C=Constraints(P,T,4);A=Compatibility(C);d=demands(b['learned']['core']);self.assertEqual(A.check(d,CAP)['status'],'excluded')
        for k in d:
            x=dict(d);x[k]-=1
            if not x[k]:del x[k]
            q=A.check(x,CAP);self.assertEqual(q['status'],'reachable');self.assertIsNotNone(replay(C,P,q))
    def test_comparison(self):
        for r in self.r:
            self.assertEqual(r['guided'],[b['index'] for b in sorted(r['heldout'],key=rank)[:2]])
            self.assertEqual(len(r['baseline']),2)
    def test_independent_panel(self):
        for a,r,e in zip(self.a,self.r,self.e):
            used=set(demands(dict(demands=a['base_core'])))
            for b in r['training']:
                if b['learned']:used.update(demands(b['learned']['core']))
            self.assertFalse(used & {freeze(k) for k,v in e['panel']})
if __name__=='__main__':unittest.main()
