import unittest,json,hashlib
from pathlib import Path
from g090_selection import *
from g090_dock import audit_probes,P
from g090_retention import audit_retention
from g090_experiment import experiment
from g089_metabolism import components
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'g090_results.json').read_text())
class G090(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_full_reproduction(self):
        self.assertEqual(json.loads(json.dumps(experiment())),DATA)
    def test_literal_and_independent_orders(self):
        for t in [D(G(D()),D()),D(G(D(),2),D(E,F))]:
            self.assertEqual(audit(t,literal=True)['orders'],count_orders(prediction(t)[0]))
        a=audit_probes(D(G(P),D(P,F)),literal=True);self.assertEqual((a['orders'],a['poset_orders'],a['unsafe']),(126,126,0))
        for tag in ('gamma','delta'):
            self.assertEqual(audit_retention(D(),tag,literal=True)['orders'],audit_retention(D(),tag)['orders'])
    def test_selective_retention(self):
        a=audit_retention(D(D(),E),'gamma',trace=True);u=Universe.from_state(a['terminal']);part=next(p for p in components(u) if a['anchor'] in p)
        self.assertTrue(set(a['protected_ids'])<=part);self.assertTrue(any(u.agents[i]=='gamma' and i not in a['protected_ids'] and u.wires.get((i,1))==(i,2) for i in part))
        self.assertEqual(a['orders'],2);self.assertEqual(a['protected_agents'],3)
        self.assertEqual(audit_retention(D(D(),E),'delta')['protected_agents'],0)
    def test_bypass(self):
        self.assertEqual(len(DATA['controls']),18)
        for a in DATA['controls']:
            self.assertGreater(a['unsafe'],0);self.assertEqual(a['orders'],0);self.assertEqual(a['bounded'],0)
        self.assertEqual(audit_probes(D(P,F),control='bypass')['unsafe'],1)
    def test_traces_and_material(self):
        rows=DATA['probes']+DATA['retention']+[x for a in DATA['large'] for x in a['runs']]
        for a in rows:
            if 'trace' in a:
                u=Universe.from_state(a['initial'])
                for ev in a['trace']:self.assertEqual(native_step(u,ev['pair']),ev)
                self.assertEqual(u.state(),a['terminal'])
            if 'births' in a:self.assertEqual(a['initial_agents']+a['births']-a['consumed'],a['final_agents'])
        self.assertEqual(DATA['large'][-1]['runs'][0]['protected_agents'],403)
if __name__=='__main__':unittest.main()
