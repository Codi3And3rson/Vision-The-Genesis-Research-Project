import unittest,hashlib
from g102_validate import *
from g102_reverse_witness import run as reverse_witness
from g099_mutual import classify

class G102(unittest.TestCase):
    def test_witnesses(self):self.assertEqual(witnesses(),read('g102_validation_witnesses.json'))
    def test_transport(self):self.assertEqual(transport_validation(),read('g102_validation_transport.json'))
    def test_diamonds(self):self.assertEqual(diamonds(),read('g102_validation_diamonds.json'))
    def test_reverse_hidden(self):self.assertEqual(jsonable(reverse_witness()),read('g102_reverse_witness.json'))
    def test_screened_frontiers(self):
        rows=read('g102_results.json');controls=read('g102_controls.json')
        for r in [rows[i] for i in (0,10,18,34,38,47)]+[controls[i] for i in (0,9,20)]:
            a=r['search'];self.assertEqual(jsonable(audit(a['initial'],**a['parameters'])),a)
            self.assertEqual(jsonable(closure(a['initial'],bound=32,limit=350)),r['closure'])
    def test_refinement_walks(self):
        s=read('g102_results.json')[38]['source']['initial']
        for color in ('gamma','delta'):
            self.assertEqual(jsonable(classify(s,cap=96,steps=256,phases=32,color=color)),read(f'g102_refine38_{color}.json'))
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
