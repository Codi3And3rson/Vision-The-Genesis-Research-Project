import unittest, hashlib,json
from pathlib import Path
from g109_experiment import local,survey as synth
from g109_scaling import run,single,double
from g109_validate import survey
from g109_boundary import *
from g106_macro import read
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def plain(x):return json.loads(json.dumps(x))
class G109(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local_small(self):
        for k in ('gamma','delta'):
            for n in (0,1):self.assertEqual(plain(local(k,n)),read(f'g109_local_{k}_{n}.json'))
    def test_scale(self):self.assertEqual(plain(run()),read('g109_scaling.json'))
    def test_rank_one(self):
        for g,d,h,e in [(1,1,1,1),(2,3,4,5),(3,4,5,6)]:
            for b in range(min(d,h)+2):
                u,p=double(g,d,h,e,b);r=verify(u,p);m=matrix_audit(u,p,r);self.assertEqual(m['cross'],g*b*e)
    def test_survey6(self):self.assertEqual(plain(synth(6,500)),read('g109_survey_6.json'))
    def test_replay_sample(self):self.assertEqual(survey(24,16),read('g109_validation_24_sample.json'))
    def test_defect_bound(self):
        for n in (6,8,12,24):
            for C,J,D,V,count in read(f'g109_survey_{n}.json')['hist']:
                self.assertLessEqual(D,1-2*J);self.assertEqual(V,2*(C-1+D))
                if C<=1:self.assertLessEqual(V,0)
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
