import unittest,hashlib,json
from pathlib import Path
from g107_cycles import local,read,canon,clone
from g107_inverse_macro import experiment
from g107_search import classify_targets,survey
from g107_frozen import verification
from g107_validate import replay,closures
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def asjson(x):return json.loads(json.dumps(x))
class G107(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local(self):self.assertEqual(asjson(local()),read('g107_local.json'))
    def test_inverse(self):self.assertEqual(asjson(experiment()),read('g107_inverse.json'))
    def test_classification(self):
        self.assertEqual(asjson(classify_targets()),read('g107_target_results.json'))
        for n in (6,8,10,12):self.assertEqual(asjson(survey(n)),read(f'g107_survey_{n}.json'))
    def test_frozen(self):self.assertEqual(asjson(verification()),read('g107_frozen.json'))
    def test_replay(self):self.assertEqual(asjson(replay()),read('g107_validation_replay.json'))
    def test_closures(self):self.assertEqual(asjson(closures()),read('g107_validation_closures.json'))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
