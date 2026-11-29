import unittest,json
from pathlib import Path
from g139_coupling import local,build
from g139_future import build_future
from g139_demo import run
from g135_identity import clone
from g136_cores import components
from g136_interfaces import cut
from g139_search import ends,pairing

def load(name):return json.loads(Path(name).read_text())
class G139(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=load('g139_coupling.json');cls.f=load('g139_future.json')['rows'];cls.s=load('g139_search.json');cls.cores={r['id']:r for r in load('g136_cores.json')['rows']}
    def test_truth_table(self):self.assertEqual(len(local()),96)
    def test_exact_replays(self):
        for r in self.c['rows']+self.f:
            u=clone(r['initial'])
            for q in r['sequence']:u.rewrite(*q)
            self.assertEqual(u.state(),r['output']);self.assertEqual(len(components(u)),3);self.assertEqual(len(r['daughter_newborns']),2)
            self.assertTrue(r['parent_boundary_verified'])
    def test_parent_projection(self):
        for r in self.c['rows']+self.f:
            u=clone(r['output']);v=clone(r['parent_after']);m={int(a):b for a,b in r['parent_mapping'].items()};g={m[a] for a in v.agents}
            self.assertEqual({a:u.agents[a] for a in g},{m[a]:s for a,s in v.agents.items()});self.assertEqual({a:b for a,b in u.wires.items() if a[0] in g},{(m[a],i):(m[b],j) for (a,i),(b,j) in v.wires.items()})
    def test_phase_confound(self):
        for c in self.cores:
            for v in (72,264,278,371):
                a=[r for r in self.c['rows'] if r['parent_id']==c and r['variant']==v];self.assertEqual({r['symbol'] for r in a},{'gamma','delta'});self.assertEqual(len({r['daughter_product_ceiling'] for r in a}),2);self.assertTrue(all(r['resource_signature']==a[0]['resource_signature'] for r in a))
    def test_future_activation(self):
        for r in self.f:
            u=clone(r['initial']);p=tuple(r['parent_consumed']);self.assertNotIn(p,u.active_pairs());n=r['prefix_count'];self.assertGreater(n,0)
            for i,q in enumerate(r['sequence'][:n]):
                self.assertTrue(all(not set(x)&set(r['relays']) for x in u.active_pairs()));u.rewrite(*q)
            self.assertIn(p,u.active_pairs());u.rewrite(*p);self.assertTrue(all(tuple(q) in u.active_pairs() for q in r['relay_pairs']))
    def test_blocked_relays(self):
        self.assertTrue(all(r['block']['blocked_relays']==4 and r['block']['steps']==256 for r in self.c['rows']))
    def test_bounds(self):
        for r in self.c['rows']+self.f:
            self.assertEqual(r['root_upper_bound'],r['output_bound']+2*sum(x!='gamma-delta' for x in r['rules']));self.assertTrue(all(t['peak']<=r['root_upper_bound'] for t in r['trials']))
    def test_search(self):
        self.assertEqual(self.s['stats'],{'growth':881,'terminal':165});self.assertEqual(len(self.s['rows']),1046);self.assertTrue(all(len(r['pump'])==8 for r in self.s['rows'] if r['status']=='growth'))
    def test_demo(self):self.assertEqual([r['daughter_recurrent_ceiling'] for r in run()],[128,112,112])
if __name__=='__main__':unittest.main()
