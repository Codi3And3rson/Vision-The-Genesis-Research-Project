import unittest,hashlib
from g106_verify import *
from g106_dual import generate_dual,verify_dual
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def asjson(x):return json.loads(json.dumps(x))
class G106(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local(self):self.assertEqual(asjson(local()),read('g106_validation_local.json'))
    def test_witnesses(self):self.assertEqual(asjson(verify_rows()),read('g106_validation_rows.json'))
    def test_closures(self):self.assertEqual(asjson(closures()),read('g106_validation_closures.json'))
    def test_dual(self):self.assertEqual(asjson(verify_dual()),read('g106_validation_dual.json'))
    def test_generation(self):
        def keys(us):return [canon(u) for u in us]
        self.assertEqual(keys(u for n in (2,3,4) for u in enumerate_small(n) if 'epsilon' not in u.agents.values() and 0 not in defect(u)[0]),keys(clone(r['initial']) for r in read('g106_small.json')['rows']))
        for n in (6,8,10,12):self.assertEqual(keys(generate(n,600,106000+n)),keys(clone(r['initial']) for r in read(f'g106_{n}.json')['rows']))
        self.assertEqual(keys(u for n in (4,6,8,10,12) for u in generate_dual(n,1800,106106+n)),keys(clone(r['initial']) for r in read('g106_dual.json')['rows']))
    def test_classification(self):
        for mode in ('small','inherited','6','8','10','12','dual'):
            rows=read(f'g106_{mode}.json')['rows']
            for r in rows[::max(1,len(rows)//20)]:
                z=audit(clone(r['initial']),bound=96 if mode=='dual' else 64,limit=800 if mode=='dual' else 128)
                self.assertEqual(z['status'],r['status']);self.assertEqual(asjson(z['prefix']),r['prefix'])
        for r in read('g106_retry.json'):
            z=audit(clone(r['initial']),bound=128,limit=6000,nsteps=1024);self.assertEqual(z['status'],r['status']);self.assertEqual(asjson(z['prefix']),r['prefix'])
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
