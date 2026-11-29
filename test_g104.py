import unittest,hashlib
from g104_defects import *
from g104_odd import run as odd_run
from g104_epsilon_polar import run as eps_run
from g104_inherited import audit
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def asjson(x):return json.loads(json.dumps(x))
class G104(unittest.TestCase):
    def test_local(self):self.assertEqual(asjson(local_audit()),read('g104_local.json'))
    def test_small3(self):
        r=resolve3();self.assertEqual(asjson(r),read('g104_small3.json'));self.assertEqual(asjson(complete_small3(r)),read('g104_all3.json'))
    def test_odd(self):self.assertEqual(asjson(odd_run()),read('g104_odd.json'))
    def test_eps(self):self.assertEqual(asjson(eps_run()),read('g104_epsilon_polar.json'))
    def test_inherited(self):self.assertEqual(asjson(audit()),read('g104_inherited.json'))
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
    def test_small2(self):
        from g103_polarity import small2
        r,c=small2();self.assertEqual(asjson(r),read('g103_small2.json')['rows']);self.assertEqual(c,read('g103_small2.json')['counts'])
