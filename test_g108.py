import unittest,hashlib,json
from pathlib import Path
from g108_validate import *
from g108_reverse_order import experiment
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def asjson(x):return json.loads(json.dumps(x))

class G108(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_small(self):self.assertEqual(small(),read('g108_small.json'))
    def test_scaling(self):self.assertEqual(scaling(),read('g108_scaling.json'))
    def test_synthesis(self):
        for n in (6,8,10,12,16,24):self.assertEqual(asjson(run(n,1400)),read(f'g108_dag_{n}.json'))
    def test_replay(self):self.assertEqual(replay(),read('g108_replay.json'))
    def test_dual(self):self.assertEqual(compare(),read('g108_compare.json'))
    def test_reverse(self):self.assertEqual(experiment(),read('g108_reverse_order.json'))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
