import unittest
from g132_check import *

class G132(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check=read('g132_check.json');cls.rows=[r for f in ('g132_realize.json','g132_refined_native.json','g132_adaptive_native.json') for r in read(f)['rows']]
    def test_class_A(self):self.assertEqual(set(classes(6,1)),count_classes(6,1));self.assertEqual(len(classes(6,1)),12)
    def test_class_B(self):self.assertEqual(set(classes(8,2)),count_classes(8,2));self.assertEqual(len(classes(8,2)),13)
    def test_solver_results(self):
        rows=read('g132_strands.json')['rows'];self.assertEqual(Counter((r['M'],r['status']) for r in rows),{(6,'unsat'):12,(8,'unknown'):13});self.assertEqual({tuple(r['lengths']) for r in rows if r['M']==6},set(classes(6,1)))
    def test_cover_only(self):
        rows=read('g132_coveronly.json')['rows'];self.assertEqual({tuple(r['lengths']) for r in rows},set(classes(6,1)));self.assertTrue(all(r['status']=='unsat' for r in rows))
    def test_pins(self):
        for r in self.check['pins']:
            M=r['spec']['order'].count('M');z=shape(r['spec']);self.assertEqual(query(M,len(z['entries']),r['lengths'],'none',3000,pin=r['spec'])['status'],'sat')
    def test_independent_phase_filter(self):self.assertEqual(self.check['stats']['fast_shape_comparisons'],1000)
    def test_native_fairness(self):
        for r in self.rows:
            c=r['witness'];u=clone(c['initial']);self.assertTrue(connected(u));self.assertLessEqual(set(u.active_pairs()),set(map(tuple,c['trace'])));self.assertFalse(any(c['shedding']));self.assertTrue(audit(r['spec'])['valid'])
    def test_native_replay(self):
        for r in self.rows:
            x=repeat_fixed(r['witness'],2);self.assertEqual(x['rewrites'],2*len(r['spec']['order']))
    def test_exact_causal_edges(self):
        for r in self.rows:self.assertEqual(set(map(tuple,shape(r['spec'])['edges'])),{(a,b) for a,b,l in r['certificate']['phase_edges']})
    def test_pump(self):
        for r in self.rows:
            c=r['witness'];g=r['phase_result']['gain'];self.assertGreater(g,0);self.assertEqual(r['certificate']['pump']['population'],len(clone(c['initial']).agents)+16*g)
    def test_best_and_full_ancestry(self):
        self.assertEqual(min(r['phase_result']['gain'] for r in self.rows),6);self.assertEqual(sum(r['phase_result']['covered_ann']==r['ledger']['M'] for r in self.rows),8)
    def test_distinct_topologies(self):self.assertEqual(len({repr(canon(clone(r['witness']['initial']))) for r in self.rows}),32)
if __name__=='__main__':unittest.main()
