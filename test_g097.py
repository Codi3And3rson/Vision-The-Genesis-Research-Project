import unittest,hashlib,json,random
from collections import Counter
from g097_synthesis import *
from g097_validation import verify_all,verify_diamonds,first_rows
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def norm(x):return json.loads(json.dumps(x))
class G097(unittest.TestCase):
    def test_generation(self):
        for n,t in ((5,700),(6,700),(8,700),(10,700),(12,100),(16,50)):
            self.assertEqual(norm([(u.state(),m) for u,m in generate(n,t,97000+n)]),[[r['initial'],r['meta']] for r in load(f'g097_tree_{n}.json')['rows']])
        self.assertEqual(norm([(u.state(),m) for u,m in mutate(350)]),[[r['initial'],r['meta']] for r in load('g097_mutation.json')['rows']])
    def test_stratified_audit(self):
        rng=random.Random(97097);rows=first_rows();n=0
        for s in sorted({r['status'] for r in rows}):
            for r in rng.sample([r for r in rows if r['status']==s],8):
                self.assertEqual(norm(audit(r['initial'])),{k:v for k,v in r.items() if k not in ('initial','meta')});n+=1
        self.assertEqual(n,40)
    def test_all_witnesses(self):self.assertEqual(verify_all(),load('g097_validation.json')['witnesses'])
    def test_diamond_and_literal(self):self.assertEqual(verify_diamonds(),load('g097_validation.json')['diamonds'])
    def test_catalog(self):
        self.assertEqual(len(CAT),107)
        from g097_subnets import SMALL,PUMPS
        self.assertEqual((len(SMALL),len(PUMPS)),(6365,1808))
        for i,(p,seq,*_) in enumerate(CAT):
            v=Universe.from_state(p.state());v.capacity=256;v.fuel=1000000
            self.assertIsNotNone(find_pump(v));self.assertGreater(replay(v,p.state(),seq,2)['increment'],0)
    def test_kernel(self):self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
