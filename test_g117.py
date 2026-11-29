import unittest,json,hashlib
from pathlib import Path
import g117_gates as gates
import g117_fair as fair
from g117_gates import *

def plain(x):return json.loads(json.dumps(x))
class G117(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_audit(self):self.assertEqual(plain(gates.audit()),read('g117_audit.json'))
    def test_serial(self):self.assertEqual(plain(gates.serial()),read('g117_serial.json'))
    def test_screen(self):self.assertEqual(plain(gates.screen()),read('g117_screen.json'))
    def test_fair(self):self.assertEqual(plain(fair.experiment()),read('g117_experiment.json'))
    def test_fair_independent(self):
        for r in read('g117_experiment.json')['rows']:
            v=clone(r['initial']);peak=len(v.agents)
            for e in r['epochs']:
                self.assertEqual(len(v.agents),e['start_population']);self.assertEqual(v.active_pairs(),[tuple(p) for p in e['service']]);self.assertTrue(e['growth'])
                for p in e['service']+e['growth']:
                    self.assertIn(tuple(p),v.active_pairs());v.rewrite(*p);self.assertTrue(mixed_cycle(v));peak=max(peak,len(v.agents))
                self.assertEqual(len(v.agents),e['end_population']);self.assertGreaterEqual(len(v.agents),e['target'])
            self.assertEqual(peak,r['peak']);self.assertEqual(v.state(),r['terminal'])
    def test_controls(self):self.assertEqual(plain(fair.controls()),read('g117_controls.json'))
    def test_controls_arcs(self):
        for r in read('g117_controls.json')['rows']:
            q=r['result'];self.assertEqual(q['status'],'bounded_terminal');nodes=[clone(s) for s in q['quotient']];seen=defaultdict(set)
            for a,b,w,p in q['arcs']:
                v=clone(nodes[a]);v.rewrite(*p);z,f,_=core_forest(v);self.assertEqual(w,len(f));self.assertIsNotNone(correspondence(z,nodes[b]));seen[a].add(tuple(p))
            for i,v in enumerate(nodes):self.assertEqual(seen[i],set(v.active_pairs()))
            self.assertEqual(q['peak'],r['full']['peak'])
    def test_long_chain(self):
        u=clone(read('g117_serial.json')['rows'][0]['release']);p=mixed_pairs(u)[0];v=clone(u);gs=[]
        for j in range(256):v,p=gates.insert_gate(v,p,('gamma','delta')[j%2]);gs.append(p)
        for p in reversed(gs):self.assertEqual(v.active_pairs(),[p]);v.rewrite(*p)
        self.assertEqual(v.agents,u.agents);self.assertEqual(v.wires,u.wires)
