import unittest,json,hashlib
from pathlib import Path
from g093_feedback import *
from g093_experiment import experiment,literal
from g086_cleanup import audit as inherited
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'g093_results.json').read_text())
class G093(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_complete_experiment(self):
        self.assertEqual(json.loads(json.dumps(experiment())),DATA)
    def test_literal(self):
        for z in DATA['literal']:
            self.assertEqual(literal(z['depths']),z)
            self.assertEqual(z['orders'],variable_audit(z['depths'])['orders'])
    def test_traces(self):
        for key,rows in DATA.items():
            for z in rows:
                if 'trace' not in z:continue
                v=Universe.from_state(z['initial'])
                for e in z['trace']:self.assertEqual(native_step(v,e['pair']),e)
                self.assertEqual(v.state(),z['terminal'])
    def test_same_environment(self):
        for n in (1,2,4,8,16):
            a,c,r,s=build(n);b,C,R,S=build(n,'idle');self.assertEqual((a.agents,c,r,s),(b.agents,C,R,S));self.assertEqual({p:q for p,q in a.wires.items() if r not in (p[0],q[0])},{p:q for p,q in b.wires.items() if r not in (p[0],q[0])});self.assertEqual(b.active_pairs(),[])
    def test_controls_and_lineage(self):
        for z in DATA['controls']:
            if z['stalled']=='deprived':self.assertEqual(z['completed'],z['missing'])
            if z['stalled']=='unsafe_bypass':self.assertEqual(z['orders'],0);self.assertEqual(z['completed'],z['bypass'])
        for z in DATA['fixed']+DATA['variable']+DATA['large']:
            for a in z['records']:
                self.assertGreater(a['new_controller'],max(a['old_controller'],a['old_reserve']));self.assertGreater(a['new_reserve'],a['new_controller'])
    def test_inherited_1(self):self.assertEqual(inherited(1,trace=False)['counts'],{'strict':33440})
    def test_inherited_4(self):self.assertEqual(inherited(4,trace=False)['counts'],{'strict':33440**4})
    def test_inherited_16(self):self.assertEqual(inherited(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
