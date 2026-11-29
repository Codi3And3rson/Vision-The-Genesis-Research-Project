import unittest,hashlib,json
from pathlib import Path
from g110_critical import run
from g110_audit import rows,replay,closure,classify
from g110_passive import verification
from g110_weighted import experiment,quotient,simple_growth
from g110_inverse import experiment as inverse
from g106_macro import read,canon,clone
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def plain(x):return json.loads(json.dumps(x))
class G110(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_generator(self):
        for j in range(3):self.assertEqual(plain(run(8,j,500)),read(f'g110_critical_8_{j}.json'))
    def test_replay(self):self.assertEqual(plain(replay(rows())),read('g110_replay.json'))
    def test_closure(self):
        for mode in ('critical','neutral'):self.assertEqual(plain(closure(rows(),mode)),read(f'g110_{mode}.json'))
    def test_inverse(self):self.assertEqual(plain(inverse()),read('g110_inverse.json'))
    def test_passive(self):self.assertEqual(plain(verification()),read('g110_passive.json'))
    def test_weighted(self):
        self.assertEqual(plain(experiment()),read('g110_weighted.json'))
        for r in read('g110_weighted_small.json')['rows']:self.assertEqual(plain(quotient(__import__('genesis_kernel').Universe.from_state(r['initial']),128,16)),r['result'])
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
