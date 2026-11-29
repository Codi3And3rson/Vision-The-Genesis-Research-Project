import unittest,json,hashlib
from pathlib import Path
from g089_metabolism import *
from g089_experiment import experiment
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'g089_results.json').read_text())
class G089(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_full_reproduction(self):
        self.assertEqual(json.loads(json.dumps(experiment())),D)
    def test_literal(self):
        for t in (balanced(2),('D',('D','E','F'),'G')):
            self.assertEqual(audit(t,literal=True)['terminal_orders'],delta_orders(t))
    def test_lineage_and_boundaries(self):
        for x in D['large']:
            for run in x['runs']:
                self.assertEqual(run['initial_agents']+run['births']-run['consumed'],run['final_agents'])
                self.assertEqual(run['final_agents'],x['composition'].get('F',0))
                self.assertTrue(all(a[0]=='carrier' for a in run['final_labels']))
                if 'trace' in run:
                    u=Universe.from_state(run['initial'])
                    for ev in run['trace']:self.assertEqual(native_step(u,ev['pair']),ev)
                    self.assertEqual(u.state(),run['terminal'])
        for x in D['docks']:self.assertEqual(x['incorrect'],0)
    def test_resource_limits(self):
        a=D['controls'];self.assertEqual(a['capacity']['terminal_orders'],80);self.assertEqual(a['capacity']['bounded_orders'],224);self.assertEqual(a['fuel']['terminal_orders'],0);self.assertEqual(a['fuel']['bounded_orders'],906096)
        u=Universe.from_state(a['disconnected']['initial']);self.assertFalse(u.active_pairs());self.assertEqual(len(components(u)),2)
    def test_nonprotected_and_extinction(self):
        self.assertEqual(sum(x['expected_loops']==0 for x in D['mixed']),100)
        t=('D','F',('D','F','F'));u,l,_=build(t);v,l=advance(u,l,u.active_pairs()[0]);p=next(p for p in v.active_pairs() if any(l[a]==('resource','2') for a in p));g=next(a for a in p if l[a]==('carrier','2'));self.assertNotEqual(v.wires.get((g,1)),(g,2));self.assertEqual(audit(t)['terminal_orders'],2)
if __name__=='__main__':unittest.main()
