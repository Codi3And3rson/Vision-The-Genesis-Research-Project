import unittest,json
from pathlib import Path
from g149_routing import role_test, native_graph, routing_graph, routes
from g149_verify import verify
from g148_cover import clone
from g149_pulse import run

class G149(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=json.loads(Path('g149_routing.json').read_text())['rows'];cls.v=json.loads(Path('g149_verify.json').read_text())['rows'];cls.w=json.loads(Path('g148_cover.json').read_text())['representatives'];cls.p=json.loads(Path('g149_pulse.json').read_text())['rows']
    def test_coverage(self):
        self.assertEqual(len(self.r),15);self.assertEqual(len(self.v),15);self.assertEqual(sum(len(x['results']) for x in self.r),50)
    def test_full_symmetry(self):
        for r,v in zip(self.r,self.v):
            self.assertEqual(set(v['automorphism_histogram']),{str(r['deck'])});self.assertEqual(set(v['event_role_histogram']),{str(3 if r['mode']=='symmetric' else 1)})
    def test_route_permutations(self):
        for r in self.r:
            for z in r['routes']:
                p=list(range(r['degree']));a=0;lag=0
                for x,y,k,q in z['path']:
                    self.assertEqual(a,x);p=[q[i] for i in p];a=y;lag+=k
                self.assertEqual((a,p,lag),(0,z['permutation'],z['lag']))
    def test_cycles(self):
        for r in self.r:
            for x in r['results']:
                self.assertEqual(len(x['cycles']),3);self.assertTrue(all(c['withheld_steps']==x['unblocked_occurrences'] and c['remaining_enabled']==1 for c in x['cycles']))
                for a,b in zip(x['cycles'],x['cycles'][1:]):self.assertEqual(a['end_period'],b['start_period'])
    def test_primary_recompute(self):
        w=next(x for x in self.w if x['id']=='264' and x['mode']=='symmetric');r=next(x for x in self.r if x['id']=='264' and x['mode']=='symmetric');v=next(x for x in self.v if x['id']=='264' and x['mode']=='symmetric');self.assertEqual(json.loads(json.dumps(role_test(w))),r);self.assertEqual(json.loads(json.dumps(verify(w))),v)
    def test_saturation(self):
        self.assertTrue(all(x['additional_native_influences']==0 and x['saturation_periods']==x['full_window_start']+x['max_dependency_lag'] for x in self.v))
    def test_pulses(self):
        self.assertEqual(len(self.p),60)
        for r in self.p:
            u=clone(r['root'])
            for q in r['trace']:u.rewrite(*q);self.assertLessEqual(len(u.agents),r['bound'])
            v=clone(r['output']);self.assertEqual((u.agents,u.wires),(v.agents,v.wires));self.assertLessEqual(r['release_at'],r['source_at']);self.assertLess(r['source_at'],r['descendant_at'])
if __name__=='__main__':unittest.main()
