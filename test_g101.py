import unittest,hashlib
from g101_validate import *
from g101_long import run as long_runs
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

class G101(unittest.TestCase):
    def test_inverse_coverage(self):
        self.assertEqual(jsonable(inverse_coverage()),read('g101_coverage.json'))
    def test_small_edges(self):
        self.assertEqual(small_edges(),read('g101_validation_small.json'))
    def test_all_saved_witnesses(self):
        self.assertEqual(jsonable(validation()),read('g101_validation_main.json'))
    def test_stratified_exact_join(self):
        rows=sorted(files('g101_exact_'),key=lambda r:r['index'])
        for i in (0,12,24,36,54,63,72,74,76,82):
            r=rows[i];a=exact_join(r['initial']);self.assertEqual(jsonable(a),{k:v for k,v in r.items() if k not in ('index','group')})
    def test_long_periods(self):self.assertEqual(jsonable(long_runs()),read('g101_long.json'))
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
