import unittest
from g133_check import *
class G133(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.comp=read('g133_components.json');cls.check=read('g133_check.json');cls.strands=read('g133_strands.json')['rows'];cls.native=read('g133_native.json')['rows']
    def test_search_counts(self):
        self.assertEqual(len(self.comp['rows']),6683);self.assertEqual(self.comp['stats']['negative_species_ideals'],0);self.assertEqual(self.comp['stats']['edge_checks'],355827)
    def test_best_cut(self):
        best=[r for r in self.comp['rows'] if r['analysis']['gain']==6];self.assertEqual(len(best),1154)
        self.assertTrue(all(r['analysis']['covered_creation']==5 and len(r['analysis']['uncovered_sources'])==2 and r['analysis']['covered_ann']==5 for r in best));self.assertEqual(min(r['analysis']['gain'] for r in self.comp['rows']),6)
    def test_exact_slot_cut(self):
        r=next(r for r in self.comp['rows'] if r['analysis']['gain']==6);self.assertGreater(cutcheck(r['spec'],r['result'],True),1);self.assertEqual(self.check['stats']['ideal_checks'],9589)
    def test_birth_flow_balance(self):
        self.assertEqual(self.comp['stats']['birth_isolated_balanced'],0);self.assertTrue(all(r['analysis']['cross_births']>0 for r in self.comp['rows']))
    def test_small_classes(self):
        rows=[r for r in self.strands if r['M']<8];self.assertEqual(len(rows),5);self.assertTrue(all(r['status']=='unsat' for r in rows));self.assertEqual({(r['M'],tuple(r['lengths'])) for r in rows},{(m,l) for m in (2,4) for l in classes(m,1)})
    def test_partition_classes(self):
        rows=[r for r in self.strands if r['M']==8];self.assertEqual({(tuple(r['lengths']),r['partition']) for r in rows},{(l,p) for l in classes(8,2) for p in ('same','different')});self.assertTrue(all(r['strong'] and r['status']=='unknown' for r in rows))
    def test_pins(self):
        self.assertEqual(self.check['stats']['pins'],12);self.assertTrue(all(r['edge_exact']=='sat' and r['strong']=='unsat' and r['opposite_partition']=='unsat' for r in self.check['pins']))
    def test_native_ancestry(self):
        self.assertEqual(len(self.native),4);self.assertTrue(all(r['native_status']=='sat' and r['connected'] and r['phase_result']['covered_ann']==8 and r['phase_result']['covered_creation']==4 for r in self.native))
    def test_native_fairness(self):
        for r in self.native:
            c=r['witness'];u=clone(c['initial']);self.assertTrue(set(u.active_pairs())<=set(map(tuple,c['trace'])));self.assertFalse(any(c['shedding']));self.assertTrue(audit(r['spec'])['valid'])
    def test_native_replay(self):
        for r in self.native:
            c=r['witness'];self.assertEqual(repeat_fixed(c,2)['rewrites'],32);self.assertEqual(compare(c),r['ann_checks'])
    def test_native_pump(self):
        for r in self.native:
            p=r['certificate']['pump'];self.assertEqual(p['gain'],8);self.assertEqual(p['population'],len(clone(r['witness']['initial']).agents)+8*p['periods'])
    def test_native_ideal_checks(self):
        self.assertEqual(self.check['stats']['native_cut_graphs'],36);self.assertEqual(self.check['stats']['native_ideal_checks'],670)
if __name__=='__main__':unittest.main()
