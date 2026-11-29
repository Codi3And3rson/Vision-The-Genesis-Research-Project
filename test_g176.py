import unittest
from g176_ledger import *
class G176(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load('g176_results.json')['rows'];cls.a=load('g176_audit.json')['rows'];cls.c=load('g176_compare.json');cls.l=load('g176_ledger.json')
    def test_coverage(self):
        self.assertEqual(len(self.rows),36);self.assertEqual(len({canon(clone(x['root'])) for x in self.rows[:24]}),24);self.assertTrue(all(x['endpoint']['complete'] and x['endpoint']['witness'] is None for x in self.rows))
    def test_bounds(self):
        for r in self.rows:
            z=r['result'];p=z['packing'];self.assertLessEqual(p['base'],p['lower']);self.assertLessEqual(p['lower'],z['lower']);self.assertLessEqual(z['lower'],z['upper']);self.assertEqual(z['exact'],z['lower']==z['upper']);self.assertEqual(p['lower'],p['base']+len(p['cores']))
            keys=[freeze(k) for d in p['cores'] for k,v in d];self.assertEqual(len(keys),len(set(keys)))
    def test_audit(self):
        self.assertEqual(len(self.a),23)
        for r in self.a:self.assertEqual(r['expected'],r['result']['upper']);self.assertTrue(r['result']['exact'])
    def test_native_and_caps(self):
        for r in self.a[:4]:
            P=clone(r['root']);T=clone(r['target']);C=Constraints(P,T,r['K']);z=optimize(C,0);self.assertLessEqual(z['lower'],r['expected']);self.assertGreaterEqual(z['upper'],r['expected']);verify_witness(C,P,z)
    def test_ledger_audit(self):
        for r in self.l['audits']:
            z=r['result'];self.assertEqual(z['status'],'no_ledger' if r['expected'] is None else 'exact');self.assertEqual(z['upper'],r['expected'])
        self.assertTrue(all(r['result']['status']=='no_ledger' for r in self.l['rows'][:24]))
    def test_comparison(self):
        self.assertEqual(len(self.c['paired']),36);self.assertEqual(len(self.c['selection']),12)
        for x in self.c['paired']:
            for k in ('guided','random'):self.assertLessEqual(x[k]['stats'].get('nodes',0),80)
        self.assertTrue(all(x['endpoint']['complete'] and not x['endpoint']['witness'] for x in self.c['selection']))
if __name__=='__main__':unittest.main()
