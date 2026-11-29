import json,random,unittest
from pathlib import Path
def load(p):return json.loads(Path(p).read_text())
from g137_assembly import stress
from g137_certify import check,groups
from g137_inverse import clone,squares,compress
from g137_demo import run
class G137(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=load('g137_assembly.json');cls.c=load('g137_certify.json');cls.s=load('g137_selector.json');cls.seed=load('g137_seed.json');cls.cores={r['id']:r for r in load('g136_cores.json')['rows']}
    def test_counts(self):
        self.assertEqual(len(self.a['pairs']),15);self.assertEqual(len(self.a['witnesses']),60);self.assertEqual(self.a['totals']['qualified'],1736);self.assertEqual(self.a['totals']['first_gates'],49968)
    def test_squares_minima(self):
        self.assertTrue(all(not list(squares(clone(r['min_state']))) for r in self.cores.values()))
    def test_native_assembly_both_orders(self):
        for w in self.a['witnesses']:
            u,a=check(w,(0,1));v,b=check(w,(1,0));self.assertEqual((u.agents,u.wires),(v.agents,v.wires));self.assertEqual(a['components'],[1,1,1,2]);self.assertEqual(len(a['surviving_births']),2)
    def test_product_bound(self):
        for r in self.a['witnesses']:
            self.assertEqual(r['product_maximum'],sum(self.cores[x]['maximum'] for x in r['core_ids']));self.assertEqual(r['root_upper_bound'],r['product_maximum']+4)
            self.assertEqual(len(r['target']['agents']),sum(self.cores[x]['minimum'] for x in r['core_ids']));self.assertEqual(len(r['initial']['agents']),len(r['target']['agents'])+2)
    def test_delayed_replay(self):
        for w in self.a['witnesses'][::5]:
            t=stress(w,w['product_maximum'],random.Random(137005),128,128);self.assertEqual(t['matches'],129)
    def test_stored_stress_totals(self):
        trials=[t for w in self.a['witnesses'] for t in w['trials']];self.assertEqual(len(trials),480);self.assertEqual(sum(t['after'] for t in trials),61440);self.assertEqual(sum(t['matches'] for t in trials),61920);self.assertTrue(all(t['groups']==2 for t in trials))
    def test_peak_attainment(self):
        self.assertEqual(len(self.c['rows']),15)
        for r in self.c['rows']:
            w=next(w for w in self.a['witnesses'] if w['core_ids']==r['core_ids']);u=clone(w['initial'])
            for p in r['assembly']['sequence']+r['peak_sequence']:u.rewrite(*p)
            self.assertEqual(len(u.agents),w['product_maximum']);self.assertEqual(r['attained'],w['product_maximum'])
    def test_selectors(self):
        self.assertEqual(len(self.s['rows']),4)
        for r in self.s['rows']:
            a,b=r['branches'];self.assertEqual(a['initial']['wires'],b['initial']['wires']);self.assertNotEqual(a['recurrent_product_ceiling'],b['recurrent_product_ceiling'])
            self.assertEqual({x for (x,s),(y,t) in zip(a['initial']['agents'],b['initial']['agents']) if s!=t},set(a['selector']))
            for w in (a,b):
                u=clone(w['initial'])
                for p in w['sequence']:u.rewrite(*p)
                self.assertEqual(u.state(),w['output']);self.assertEqual(len(groups(u)),2);self.assertEqual(w['root_upper_bound'],w['output_bound']+6);self.assertLessEqual(w['observed_peak'],w['output_bound'])
    def test_single_core(self):
        x=load('g137_single.json');self.assertEqual(len(x['rows']),3)
        for r in x['rows']:
            u=clone(r['initial']);a=set(u.agents)
            for p in r['sequence']:u.rewrite(*p)
            self.assertEqual(set(u.agents)-a,set(r['surviving_births']))
            self.assertEqual(len(r['surviving_births']),3)
    def test_demo(self):
        x=run();self.assertEqual(x['assembly_population'],[26,28,26,24]);self.assertEqual(x['attained_product_maximum'],104);self.assertEqual(x['conservative_root_upper_bound'],108)
if __name__=='__main__':unittest.main()
