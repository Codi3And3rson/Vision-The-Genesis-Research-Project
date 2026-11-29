import json, unittest
from collections import Counter
from g066_exchange import ROOT, audit, scan, continuation_world, loop
from genesis_kernel import Universe, digest
from g064_recurrence import native_step

class ExchangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=json.loads((ROOT/'g066_results.json').read_text())
    def test_small_screen(self):
        result=scan(3)
        self.assertEqual(result['summary'],self.data['summary'][:3]);self.assertFalse(result['witnesses'])
    def test_audit_reproduce(self):
        for a in self.data['continuation']:
            actual=audit(a['n'],a['receipt']);self.assertEqual(json.loads(json.dumps(actual)),a)
    def test_cuts(self):
        for a in self.data['cuts']:
            actual=audit(a['n'],a['receipt'],a['cut']);self.assertEqual(json.loads(json.dumps(actual)),a)
            self.assertEqual(set(a['counts']),{'terminal_reject'})
    def test_replay_all_examples(self):
        for a in self.data['continuation']+self.data['cuts']:
            for example in a['examples'].values():
                u=Universe.from_state(a['initial'])
                for ev in example['trace']:
                    self.assertIn(tuple(ev['pair']),u.active_pairs());self.assertEqual(native_step(u,ev['pair']),ev)
                    self.assertEqual(len(ev['consumed']),2);self.assertEqual((len(ev['born'])-2)%2,0)
                self.assertEqual(u.state(),example['terminal'])
                self.assertFalse(u.active_pairs())
    def test_two_step_replacement(self):
        u,r=continuation_world();initial_count=len(u.agents);u.rewrite(*u.active_pairs()[0]);self.assertEqual(len(u.active_pairs()),1)
        self.assertFalse(loop(u,u.wires[(r['docks'][0],1)][0]));u.rewrite(*u.active_pairs()[0]);self.assertEqual(len(u.agents),initial_count)
        self.assertTrue(loop(u,u.wires[(r['docks'][0],1)][0]));self.assertNotIn(r['core'],u.agents)
        self.assertNotIn(r['tokens'][0],u.agents)
    def test_material_and_strictness(self):
        for a in self.data['continuation']:
            self.assertEqual(a['terminal_steps'],[a['n']*(3 if a['receipt'] else 2)])
            self.assertTrue(all(k.startswith('success_') for k in a['counts']))
            for ex in a['examples'].values():
                self.assertEqual(len(ex['terminal']['agents']),2*a['n']+1)
                rules=Counter(e['rule'] for e in ex['trace']);self.assertEqual(rules['gamma-delta'],a['n']);self.assertEqual(rules['delta-delta'],a['n']);self.assertEqual(rules['gamma-gamma'],a['n'] if a['receipt'] else 0)
        a=self.data['continuation'][-1];self.assertEqual(sum(a['counts'].values()),635826313015);self.assertEqual(a['counts']['success_strict'],24344320)

if __name__=='__main__':unittest.main()
