import unittest,hashlib
from pathlib import Path
from g099_validate import *
from g099_refine import resolve
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

class G099(unittest.TestCase):
    def test_layouts(self):self.assertEqual(verify_layouts(),load('g099_validation_layouts.json'))
    def test_witnesses(self):self.assertEqual(verify_witnesses(),load('g099_validation_witnesses.json'))
    def test_prefix(self):self.assertEqual(verify_prefix(),load('g099_validation_prefix.json'))
    def test_refinements(self):
        for mode,f in [('cleanup','g099_refined.json'),('dual','g099_refined_dual.json')]:self.assertTrue(equal(resolve(mode),load(f)))
    def test_stratified_classifier(self):
        rng=random.Random(99099);n=0
        for mode,ns in [('cleanup',(4,6,8,10)),('dual',(6,8,10))]:
            for size in ns:
                rows=load(f'g099_{mode}_{size}.json')['rows']
                for s in sorted({r['status'] for r in rows}):
                    group=[r for r in rows if r['status']==s]
                    for r in rng.sample(group,min(4,len(group))):
                        col='gamma' if mode=='cleanup' else other(r['meta'][0]);a=classify(r['initial'],color=col)
                        self.assertTrue(equal(a,{k:v for k,v in r.items() if k not in ('initial','meta','local')}));n+=1
        for r in rng.sample(load('g099_exhaustive.json')['strict'],32):self.assertTrue(equal(classify(r['initial']),r['classification']));n+=1
        print('Stratified classifier records:',n,flush=True)
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
