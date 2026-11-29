import unittest,json,hashlib
from g088_collector import *
from g088_experiment import reverse_calibration,last_inverse
from g086_cleanup import audit as integrated
class G088(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local_literal(self):
        self.assertEqual(audit(local_baseline())['counts'],{'strict':836})
        self.assertEqual(audit(local_baseline(),limit=50000,literal=True)['counts'],{'strict':836})
    def test_inverse(self):
        self.assertEqual(len(reverse_calibration()['steps']),11)
        self.assertEqual(last_inverse()['count'],40)
    def test_synthesis(self):
        for name,gen in [('local',local_candidates()),('sample',sample_candidates())]:
            saved=json.loads((ROOT/f'g088_{name}.json').read_text());rows=saved['rows'];actual=list(gen)
            self.assertEqual(len(actual),len(rows))
            for u,row in zip(actual,rows):self.assertEqual(u.state(),row['initial'])
            for u,row in zip(actual[::31],rows[::31]):
                a=audit(u,limit=200,stop=True);self.assertEqual((a['counts'],a['states']),(row['counts'],row['states']))
    def test_integrated(self):
        for n in (1,2,4,8,16):self.assertEqual(integrated(n,trace=False)['counts'],{'strict':33440**n})
    def test_ancestry(self):
        a=audit(local_baseline())['examples']['strict'];u=Universe.from_state(a['state']);self.assertFalse(set(a['first'])&u.agents.keys());c=u.wires[(2,1)][0];self.assertNotIn(c,a['collector_birth']);self.assertTrue(a['ancestry'][c]&2)
if __name__=='__main__':unittest.main()
