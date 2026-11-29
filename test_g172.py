import unittest
from g172_demo import *
class G172(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=collect()
    def test_local_native_templates(self):
        n,r=native_templates();self.assertEqual(n,4545);self.assertEqual(len(r),3056)
    def test_abstract_closure(self):
        a=load('g172_abstract.json');self.assertEqual(len(a['repairs']),6);self.assertTrue(all(r['history'][-1]==432 and not r['excluded'] for r in a['repairs']));self.assertGreater(self.z['abstract_controls_proper_star_sets'],0)
    def test_signature_minimum(self):
        self.assertEqual(self.z['old_missing'],18);self.assertEqual(self.z['new_signature_witnesses'],2);self.assertEqual(self.z['still_missing'],16);self.assertEqual(self.z['audit']['minima_checks'],1330)
    def test_repair(self):self.assertEqual(self.z['repair']['negative'],18)
    def test_integrated(self):self.assertEqual(self.z['integrated']['cases'],72);self.assertEqual(self.z['integrated']['witnesses'],0)
    def test_redesign(self):
        self.assertEqual(self.z['screened'],36);self.assertEqual(self.z['screen_passed'],17);self.assertEqual(self.z['redesign']['cases'],108);self.assertEqual(self.z['redesign']['witnesses'],0)
    def test_regenerate_short_minima(self):
        from g172_audit import run
        expected=load('g172_audit.json');self.assertEqual(norm(run()),expected)
    def test_representative_negative(self):
        r=load('g168_repair.json')['rows'][0];R=clone(r['remainder']);P=clone(r['root']);z=solve(R,P,12,1000);self.assertTrue(z['complete']);self.assertIsNone(z['witness']);self.assertEqual(z['root_conflict']['upper'],0)
if __name__=='__main__':unittest.main()
