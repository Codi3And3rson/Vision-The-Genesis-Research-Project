import json,unittest
from collections import Counter
from g067_protected import ROOT,audit,world
from genesis_kernel import Universe
from g064_recurrence import native_step
from g066_exchange import loop
class ProtectedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=json.loads((ROOT/'g067_results.json').read_text())
    def test_exact_baselines(self):
        for a in self.data['baseline']:
            n=a['n'];self.assertEqual(a['counts'],{'strict':4**n});self.assertEqual(a['terminal_steps'],[10*n]);self.assertEqual(a['states'],12*n+1)
            self.assertEqual(json.loads(json.dumps(audit(n))),a)
    def test_cuts(self):
        for a in self.data['cuts']:
            self.assertEqual(json.loads(json.dumps(audit(2,cut=a['cut']))),a)
        accepted=[a['cut'] for a in self.data['cuts'] if 'strict' in a['counts']]
        self.assertEqual(accepted,[21,26])
    def test_bypasses(self):
        for a in [self.data['bypass']]+self.data['isolated_bypasses']:
            self.assertEqual(json.loads(json.dumps(audit(2,bypass=a['bypass']))),a)
            self.assertNotIn('strict',a['counts']);self.assertGreater(a['counts']['terminal_only'],0)
    def test_replay(self):
        for a in self.data['baseline']+self.data['cuts']+[self.data['bypass']]+self.data['isolated_bypasses']:
            for ex in a['examples'].values():
                u=Universe.from_state(a['initial'])
                for ev in ex['trace']:
                    self.assertIn(tuple(ev['pair']),u.active_pairs());self.assertEqual(native_step(u,ev['pair']),ev)
                self.assertEqual(u.state(),ex['terminal']);self.assertFalse(u.active_pairs())
    def test_accounting(self):
        for a in self.data['baseline']:
            n=a['n'];ex=a['examples']['strict'];u=Universe.from_state(ex['terminal']);self.assertEqual(len(a['initial']['agents']),16*n+1);self.assertEqual(len(u.agents),4*n+1)
            self.assertEqual(sum(len(e['born']) for e in ex['trace']),8*n);self.assertEqual(sum(len(e['consumed']) for e in ex['trace']),20*n)
            self.assertTrue(loop(u,ex['core_lineage'][-1]));self.assertNotIn((ex['core_lineage'][-1],0),u.wires)
            self.assertEqual(len(set(ex['core_lineage'])),n+1);self.assertEqual(len(set(ex['output_lineage'])),n)
    def test_initially_single_active_pair(self):
        for n in (1,2,4,16):
            u,r=world(n);self.assertEqual(u.active_pairs(),[(r['core'],r['stages'][0]['token'])])
if __name__=='__main__':unittest.main()
