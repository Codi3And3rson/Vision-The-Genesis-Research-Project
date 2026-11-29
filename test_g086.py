import json,unittest
from g086_cleanup import ROOT,world,audit,ROLES,KINDS,BIRTH,loop
from g086_experiment import preparation_literal,replay
from genesis_kernel import Universe
D=json.loads((ROOT/'g086_results.json').read_text())
class TestG086(unittest.TestCase):
    def test_baselines(self):
        for a in D['baseline']:
            n=a['n'];u,m=world(n);self.assertEqual(u.active_pairs(),[(m['ids']['core'],m['stages'][0]['t'])]);b=audit(n,trace=False)
            self.assertEqual(b['counts'],{'strict':33440**n});self.assertEqual(b['states'],a['states']);self.assertEqual(b['peak'],a['peak'])
    def test_literal_preparation(self):
        a=preparation_literal();self.assertEqual(a['counts'],{'strict':836,'internal_k_before_core_ready':444,'internal_k_after_core_ready':392});self.assertEqual(a['counts'],D['preparation']['counts'])
        b=preparation_literal('carrier_bypass');self.assertEqual(b['counts'],D['bypass_preparation']['counts']);self.assertGreater(b['counts']['unsafe'],0)
    def test_native_lineage_and_material(self):
        for a in D['baseline']:
            r=replay(a);n=a['n'];self.assertEqual(r['initial'],5+18*n);self.assertEqual(r['births'],36*n);self.assertEqual(r['consumed'],52*n);self.assertEqual(r['final'],5+2*n);self.assertEqual(r['rewrites'],26*n);self.assertEqual(len(r['cleaner_lineage']),n)
            for i,old,q,c in r['cleaner_lineage']:
                self.assertNotEqual(old,q);self.assertGreater(c,q)
            v=Universe.from_state(a['examples']['strict']['state']);self.assertEqual(v.active_pairs(),[])
    def test_controls(self):
        for k,a in D['controls'].items():
            b=audit(2,control=k,limit=4000,trace=False);self.assertEqual(b['counts'],a['counts']);self.assertGreater(b['counts'].get('unsafe',0)+b['counts'].get('terminal_reject',0),0);self.assertFalse(any('bound' in k for k in b['counts']))
    def test_cuts(self):
        neutral=[]
        for a in D['cuts']:
            b=audit(2,cut=a['cut'],limit=4000,trace=False);self.assertEqual(b['counts'],a['counts']);self.assertFalse(any('bound' in k for k in b['counts']))
            if b['counts'].get('strict'):neutral.append(a['cut'])
        self.assertEqual(neutral,[46])
    def test_shared_role_connections(self):
        u,m=world(2);s,z=m['stages'];self.assertEqual(u.wires[(m['ids']['collector'],0)],(s['h'],2));self.assertEqual(u.wires[(s['k'],2)],(z['h'],2));self.assertNotIn('d',s);self.assertNotIn('a',s)
        self.assertEqual(len(u.agents),41)
if __name__=='__main__':unittest.main()
