import unittest, hashlib
from g100_validate import *
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

class G100(unittest.TestCase):
    def test_layout_counts(self):
        # Full generation/re-audit performed separately by g100_validate.py layouts.
        self.assertEqual(read('g100_validation_layouts.json'),{'layouts':32432,'visits':413117,'protected_paths':25324})
        rng=random.Random(100001)
        for f in sorted(Path('.').glob('g100_linked_*.json'))+[Path('g100_delayed.json')]:
            rows=read(f)['rows']
            for status in sorted({r['status'] for r in rows}):
                group=[r for r in rows if r['status']==status]
                for r in rng.sample(group,min(5,len(group))):
                    a=(audit_delayed if f.name=='g100_delayed.json' else audit)(Universe.from_state(r['initial']));self.assertEqual(a['status'],r['status'])
                    if r['audit'] is not None:self.assertTrue(equal(a,r['audit']))
    def test_follow(self):self.assertEqual(validate_follow(),read('g100_validation_follow.json'))
    def test_distinct(self):
        keys=set()
        for f in sorted(Path('.').glob('g100_linked_*.json'))+[Path('g100_delayed.json')]:
            for r in read(f)['rows']:
                k=canon(Universe.from_state(r['initial']));self.assertNotIn(k,keys);keys.add(k)
        self.assertEqual(len(keys),32432)
    def test_exact_return(self):
        for f in sorted(Path('.').glob('g100_linked_*.json'))+[Path('g100_delayed.json')]:
            self.assertFalse(any(r['audit'] and r['audit']['exact'] for r in read(f)['rows']))
    def test_continuation_classification(self):
        d=read('g100_follow.json');self.assertEqual(d['stats'],{'local_contract_lost':2440});self.assertEqual(d['depths'],{'1':2440});self.assertEqual(d['classifications'],{'directed_growth':1081,'one_color_pump':799,'normal_form':560})
        for r in d['rows'][::37]:self.assertTrue(equal(classify(r['terminal'],cap=64,steps=160,phases=32),r['classification']))
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
