import unittest,json
from collections import Counter
from g143_guard import *
from g143_multi import boundary_projection,module,check_trace
class G143(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=json.load(open('g143_guard.json'));cls.m=json.load(open('g143_multi.json'))
    def test_placements(self):
        self.assertEqual(self.g['placements'],dict.fromkeys(KINDS,6246));self.assertEqual(len(self.g['local']),60)
    def test_orders(self):
        self.assertEqual(sum(r['orders'] for r in self.g['local']),210);self.assertEqual(sum(r['nodes'] for r in self.g['local']),570)
    def test_birth_and_annihilation_transport(self):
        self.assertEqual(self.g['stats']['boundary_changes'],307)
        for rule in ('gamma-delta','gamma-gamma','delta-delta'):self.assertGreater(self.g['stats']['interface_touch_'+rule],0)
    def test_native_replay(self):
        for r in self.g['rows'][::10]:
            self.assertEqual(check_trace(r)['strand_checks'],len(r['trace']))
    def test_independent_projection(self):
        self.assertEqual(self.m['independent']['strand_checks'],self.g['stats']['exact_projection_checks']);self.assertEqual(self.g['stats']['projected_steps'],20820)
    def test_simultaneous(self):
        rs=self.m['multi'];self.assertEqual(len(rs),30);self.assertEqual(sum(r['guards'] for r in rs),345);self.assertEqual(sum(r['full'] and r['initial_parent_active']==0 for r in rs),12)
        for r in rs:self.assertLessEqual(r['projection_peak'],r['root_bound']);self.assertEqual(r['root_bound'],r['extra']+r['product_maximum'])
    def test_guard_not_repair(self):
        self.assertEqual(Counter(r['status'] for r in self.m['wrappers']),{'growth_preserved':6,'readout_preserved':3});self.assertTrue(all(r['population_increase']==16 for r in self.m['wrappers'] if r['status']=='growth_preserved'))
    def test_standalone_local(self):
        cores=json.load(open('g136_cores.json'))['rows'];c=next(x for x in cores if x['id']=='264');ref,groups=product(clone(c['min_state']),clone(c['min_state']));a,b=[next(w for w in wires(ref) if w[0][0] in g) for g in groups]
        for k in KINDS:
            u=clone(ref);m=insert(u,a,b,k);self.assertTrue(same(boundary_projection(u,[module(m)]),ref));self.assertTrue(same(discharge(u,m['ids'])[0],ref))
