import unittest
from g183_research import *
from g183_commutation import run as commute
class G183(unittest.TestCase):
    def test_diamond(self):self.assertEqual(norm(commute()),read('g183_commutation.json'))
    def test_fair(self):
        r=next(r for r in read('g182_results.json')['rows'] if 'initial' in r);z=audit(r,'reverse',183001);self.assertGreater(z['residual'],0);self.assertLessEqual(z['rounds'],z['construction'])
    def test_prefix(self):
        r=next(r for r in read('g182_results.json')['rows'] if 'initial' in r);p=next(p for p in read('g182_schedule.json')['rows'] if p['label']==r['label'] and p['policy']=='max');z=audit(r,'prefix',1,p['trace']);self.assertGreaterEqual(z['steps'],z['prefix_len'])
    def test_template(self):
        r=chain(Universe.from_state(read('g174_daughters.json')['rows'][0]['root']),3,123);self.assertEqual(len(r['archive_ids']),126);self.assertEqual(len(r['outputs']),3);self.assertEqual(len(r['trace']),1569);self.assertGreater(audit(r,'shuffle',1)['residual'],0)
    def test_results(self):
        z=read('g183_results.json');self.assertEqual(len(z['fair']),48);self.assertEqual(len(z['prefix']),18);self.assertEqual(len(z['chains']),12)
if __name__=='__main__':unittest.main()
