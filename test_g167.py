import unittest
from g167_demo import *
class TestG167(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=demo()
    def test_primary(self):
        self.assertEqual((self.d['primary']['roots'],self.d['primary']['events'],self.d['primary']['splits']),(207,34376,132))
    def test_mutations(self):self.assertEqual((self.d['mutations']['roots'],self.d['mutations']['events']),(48,14036))
    def test_transient(self):self.assertEqual(self.d['transient'],dict(rounds=120,events=1741,splits=79,extinctions=78,single_component_round=119,excluded_lengths_at_most=119))
    def test_active_bounds(self):self.assertEqual((self.d['primary']['improved_bounds'],self.d['mutations']['improved_bounds']),(5,8))
    def test_calibration(self):self.assertEqual((self.d['calibration']['daughters'],self.d['calibration']['steps'],self.d['calibration']['turnover']),(14,1792,14))
    def test_branches(self):self.assertEqual(self.d['certified_phase_matches'],2)
    def test_no_exact_reproduction(self):
        self.assertFalse(self.d['exact_reproductive_constructor']);self.assertEqual(sum(self.d[k]['expanding_matches'] for k in ('primary','mutations','extensions','branch_scans')),0)
if __name__=='__main__':unittest.main()
