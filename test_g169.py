import unittest
from g169_demo import *
class G169(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=demo()
    def test_closed(self):
        self.assertEqual(self.z['closed_negative'],12);self.assertEqual(self.z['inherited_zero_defect_exclusions'],6)
    def test_dependencies(self):
        self.assertEqual(self.z['dependency_audit']['roots'],31);self.assertEqual(self.z['dependency_audit']['ideals'],4154)
    def test_ledger(self):
        self.assertEqual(self.z['extension_stats']['replayed'],5);self.assertEqual(self.z['extension_stats']['defect_rejected'],5)
    def test_cover(self):
        self.assertEqual(self.z['covers'],51468);self.assertEqual(self.z['cover_stats']['nodes'],234001)
    def test_positive(self):
        self.assertEqual(self.z['positive_witnesses'],5)
    def test_no_reproduction_claim(self):
        self.assertFalse(self.z['exact_reproduction'])
if __name__=='__main__':unittest.main()
