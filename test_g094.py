import unittest,json,hashlib
from pathlib import Path
from g094_recycling import search,feedback_candidates,walk
from g094_general import sample,cycle
from g094_register import experiment as register_experiment
from g094_experiment import exact_small,repeat
from g094_graph import graph
from g064_recurrence import native_step,verify_mapping
from genesis_kernel import Universe
from g093_feedback import variable_audit
from g086_cleanup import audit as inherited
ROOT=Path(__file__).resolve().parent
def data(n):return json.loads((ROOT/n).read_text())
def norm(x):return json.loads(json.dumps(x))
class G094(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_exact_small(self):self.assertEqual(norm(exact_small()),data('g094_results.json')['small'])
    def test_feedback_screen(self):
        for n,m in ((6,0),(8,3000),(10,6000),(12,4000)):
            self.assertEqual(norm(search(n,m)),data(f'g094_search_{n}.json'))
    def test_general_witnesses(self):
        d=data('g094_general.json')
        for r,g in zip(d['cycle_entries'],d['graph_audits']):
            u=Universe.from_state(r['entry']);a=Universe.from_state(r['entry'])
            for p in r['pairs']:u.rewrite(*p)
            self.assertEqual(u.state(),r['terminal']);self.assertTrue(verify_mapping(a,u,{int(k):v for k,v in r['mapping'].items()}))
            self.assertEqual(norm(graph(r['entry'],g['capacity'],limit=600)),g)
    def test_register(self):
        x=data('g094_register.json');self.assertEqual(norm(register_experiment(data('g094_general.json')['cycle_entries'])),x)
        for r,g in zip(x['witnesses'],data('g094_open_audits.json')):self.assertEqual(norm(graph(r['initial'],16,limit=2000)),g)
    def test_long_replay(self):
        for r,z in zip(data('g094_register.json')['witnesses'],data('g094_results.json')['runs']):
            self.assertEqual(norm(repeat(r)),z)
            u=Universe.from_state(z['initial']);a=Universe.from_state(z['initial']);fixed=set(z['fixed']);anchors=r['anchors'];anchor_wires={p:q for p,q in a.wires.items() if p[0] in anchors}
            for rec in z['records']:
                for e in rec['trace']:
                    self.assertEqual(native_step(u,e['pair']),e)
                    self.assertEqual({p:q for p,q in u.wires.items() if p[0] in anchors},anchor_wires)
                self.assertTrue(verify_mapping(a,u,{int(k):v for k,v in rec['mapping'].items()}))
            self.assertEqual(u.state(),z['terminal'])
    def test_g093_feedback(self):
        for n in (1,4,16):self.assertEqual(variable_audit([1]*n)['orders'],5**n)
    def test_g086_4(self):self.assertEqual(inherited(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(inherited(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
