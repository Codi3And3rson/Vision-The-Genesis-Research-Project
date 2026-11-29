import unittest,json,hashlib
from pathlib import Path
from g112_exchange import survey,batch_survey
from g112_validate import replay,controls,minimal_trap,mixed_ann_trap
from g112_macro import search,nonlinear
from g111_forest import read
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def plain(x):return json.loads(json.dumps(x))
class G112(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_target(self):self.assertEqual(plain(survey()),read('g112_target.json'))
    def test_batch(self):self.assertEqual(plain(batch_survey()),read('g112_batch.json'))
    def test_traps(self):self.assertEqual(minimal_trap()['passive'],[5]);self.assertEqual(len(mixed_ann_trap()['passive']),2)
    def test_replay(self):self.assertEqual(plain(replay()),read('g112_replay.json'))
    def test_macros(self):self.assertEqual(plain(search()),read('g112_macros.json'))
    def test_nonlinear(self):self.assertEqual(nonlinear(),read('g112_nonlinear.json'))
    def test_controls(self):self.assertEqual(plain(controls()),read('g112_controls.json'))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
