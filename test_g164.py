import unittest
from g164_demo import *
from g164_search import multi_mapping

class TestG164(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=demo();cls.controls=load('g164_controls.json')['rows'];cls.inverse=load('g164_inverse.json')
    def test_controls(self):
        self.assertEqual(self.z['controls']['roots'],20);self.assertEqual(self.z['controls']['events'],460);self.assertEqual(self.z['controls']['continuation_steps'],2560)
        self.assertEqual(sum(r['stats']['newborn_consumed']>0 for r in self.controls),16)
    def test_recycling(self):
        self.assertEqual(self.z['controls']['destroyed'],53);self.assertEqual(self.z['controls']['newborn_consumed'],24)
        for r in self.controls:self.assertGreaterEqual(r['parent_blocks'],1);self.assertFalse(r['returning']);self.assertLess(r['stats']['destroyed'],r['stats']['mixed']-r['daughter_blocks'])
    def test_ledger_and_lower_bound(self):
        d,_=phase_data();self.assertEqual(len(blocks(d)),0)
        for k,required in enumerate((2,1,0)):
            m,g,a,_=ledger(d,k);self.assertEqual(max(0,m-len(blocks(d))-2*(g+a)+(k+1)//2),required)
    def test_inverse_family_count(self):
        for r in self.inverse['local']['enumeration']:
            u=clone(r['endpoint']);E=len(wires(u));B=len(blocks(u));self.assertEqual(sum(r['candidates'].values()),B+8*E*E+16*E+6)
        self.assertEqual(self.z['inverse_trace_audit']['mixed_inverse'],324);self.assertEqual(self.z['inverse_trace_audit']['ann_inverse_four_exterior'],184)
    def test_zero_and_two_exterior(self):
        u=Universe(capacity=10000,fuel=1000000)
        for sp in ('gamma','delta'):
            for v,p in inverse_ann_small(u,sp):self.assertEqual(phi(v),7);v.rewrite(*p);self.assertFalse(v.agents)
        self.assertGreater(self.z['local_inverse_audit']['ann_2'],0)
    def test_exact_bridge(self):
        h=self.z['bridge_counts'];self.assertEqual(sum(h.values()),21294);self.assertEqual(h['gamma:0']+h['delta:0'],349)
    def test_suffix_stitch(self):self.assertEqual(self.z['successful_inverse_suffix_stitches'],20)
    def test_search_accounting(self):
        self.assertEqual(self.z['search']['cases'],15);self.assertEqual(self.z['search']['forward']['native_trials'],49232);self.assertEqual(self.z['search']['backward']['inverse_trials'],3893);self.assertFalse(self.z['search']['returning_constructor'])
    def test_disjoint_mapping(self):
        d,_=phase_data();u,_=product(d,d);v,_=product(d,d);self.assertTrue(verify_mapping(u,v,multi_mapping(u,v)))
