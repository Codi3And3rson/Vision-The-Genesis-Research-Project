import unittest,collections
from g156_skeleton import *
from g156_lineage import frontier,obligations
from g156_bounds_verify import independent_bound,audit_trace
from g156_verify import extract
from g156_alt import alt_solve
from g156_small import random_specs
from g156_closure import check

class G156(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c={r['id']:clone(r['min_state']) for r in load('g136_cores.json')['rows']};cls.s=load('g156_skeleton.json');cls.v=load('g156_verify.json');cls.l=load('g156_lineage.json');cls.b=load('g156_bounds_verify.json')
    def test_independent_bounds(self):
        for id,d in self.c.items():
            a=frontier(d,daughter_groups(d));b=independent_bound(d);self.assertEqual((a['minimum_mixed'],a['minimum_events']),(b['minimum_mixed'],b['minimum_events']));self.assertEqual(a['minimum_events'],18 if id=='264' else 21)
    def test_native_birth_audit(self):
        s=collections.Counter()
        for r in load('g155_birth.json')['rows']:
            audit_trace(r['root'],r['trace'],r['final'],s)
            for t in r['trials']:audit_trace(r['root'],t['trace'],t['final'],s)
        self.assertEqual(dict(s),self.b['trace_audit']);self.assertEqual(s['sibling_mixed_transfers'],954)
    def test_known_recurrence(self):
        for r in load('g155_reconverge.json')['rows'][::8]:
            u,st,ev,m,_=extract(r['witness']);z=solve(st,ev,m,{},None);self.assertIn(z['status'],('native_witness','partial_fixed_point'))
            if len(u.wires)==3*len(u.agents):self.assertEqual(solve(st,ev,m,{},None,pin=u)['status'],'native_witness')
    def test_independent_rejections(self):
        for r in self.s['rows'][::23]:
            s=r['spec'];st,ev,m,o=build(s['order'],{k:list(map(tuple,v)) for k,v in s['assign'].items()});dm={int(x):o[tuple(y)] for x,y in s['daughter_slots'].items()};a=solve(st,ev,m,dm,self.c[r['parent']]);b=alt_solve(st,ev,m,dm,self.c[r['parent']]);self.assertEqual(a,r['result']);self.assertTrue(b==a['status'] or {b,a['status']}<={'contradiction_daughter','contradiction_cross'})
    def test_exhaustive_small(self):
        c=collections.Counter()
        for s in random_specs():
            if s['group']!='exhaustive_M2':break
            st,ev,m,o=build(s['order'],s['assign']);z=solve(st,ev,m,{j:v for j,v in enumerate(o.values())},None);c[z['status']]+=1
        self.assertEqual(dict(c),{'contradiction_cross':1456,'contradiction_principal':272})
    def test_search_ledger(self):
        self.assertEqual(len(self.s['rows']),6000);self.assertEqual(self.v['stats']['independent_skeleton_rechecks'],6000);self.assertEqual(self.v['delay_variants']['delay_variants'],12096)
        small=load('g156_small.json');self.assertFalse(small['witnesses']);self.assertEqual(sum(x['skeletons'] for x in small['stats'].values()),69728)
        for q in (load('g156_closure.json')['target'],load('g156_closure.json')['small'],self.l):
            self.assertFalse(q['rows'])
            for r in q['stats'].values():self.assertEqual(r['admitted'],sum(r.get(k,0) for k in ('contradiction_principal','contradiction_cross','contradiction_daughter')))
if __name__=='__main__':unittest.main()
