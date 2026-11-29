import unittest,hashlib
from g105_closure import *
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def asjson(x):return json.loads(json.dumps(x))
class G105(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local(self):self.assertEqual(local_audit(),read('g105_local.json'))
    def test_four(self):self.assertEqual(asjson(four_cycles()),read('g105_four.json'))
    def test_inherited(self):self.assertEqual(asjson(inherited()),read('g105_inherited.json'))
    def test_random(self):self.assertEqual(asjson(random_run()),read('g105_random.json'))
    def test_small(self):self.assertEqual(asjson(small_run()),read('g105_small.json'))
    def test_closure(self):self.assertEqual(asjson(verify_small()),read('g105_closure.json'))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
