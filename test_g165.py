import unittest
from g165_demo import *
class TestG165(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=demo();cls.z=load('g165_results.json')
    def test_filter(self):self.assertEqual(self.d['inverse_filter'],dict(unfiltered=3948,filtered_replays=5052,comparisons=30))
    def test_diamonds(self):self.assertEqual(self.d['diamonds'],dict(roots=349,diamonds=667))
    def test_recurrence(self):
        a=[r for r in self.z['rows'] if r['label'].startswith('phase')];self.assertEqual(len(a),5);self.assertTrue(all(r['complete'] and r['matches'] for r in a))
    def test_negative_controls(self):
        a=[r for r in self.z['rows'] if 'alternate' in r['label']];self.assertEqual(len(a),5);self.assertTrue(all(r['complete'] and not r['matches'] for r in a))
    def test_productive_suffixes(self):
        a=[r for r in self.z['rows'] if 'suffix' in r['label']];self.assertEqual(len(a),4);self.assertTrue(all(r['complete'] and r['matches'] for r in a))
    def test_caps(self):self.assertEqual(self.d['search']['unresolved_products'],2);self.assertFalse(self.d['exact_returning_constructor'])
    def test_sleep(self):
        r=self.d['causal_reduction'];self.assertEqual(r['raw']['schedules'],3591);self.assertEqual(r['reduced']['schedules'],407);self.assertEqual(r['endpoint_incidences'],407)
    def test_fair(self):
        r=self.d['fair_cycle'];self.assertTrue(r['turnover']);self.assertEqual(r['period'],48);self.assertEqual(r['trials'],16);self.assertEqual(r['max_periods'],2)
    def test_two_inverse_layers(self):
        r=load('g165_deep.json')['rows'];self.assertTrue(r);self.assertTrue(all(x['complete'] and len(x['backward_layers'])==3 and x['matches'] for x in r))
    def test_recompute_negative(self):
        r=next(x for x in self.z['rows'] if 'alternate' in x['label']);x=meet(clone(r['root']),clone(r['target']),tuple(r['quota']),r['K'],r['split']);self.assertTrue(x['complete']);self.assertEqual(x['matches'],0);self.assertEqual(x['backward'],r['backward'])
if __name__=='__main__':unittest.main()
