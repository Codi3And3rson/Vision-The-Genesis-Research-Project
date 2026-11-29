import unittest,json
from pathlib import Path
from g059_token import experiment,build,INITIAL_KINDS,EDGE_BANK
class TestG059(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.d=experiment()
 def test_reproduce(self):self.assertEqual(json.loads(json.dumps(self.d)),json.loads(Path('g059_results.json').read_text()))
 def test_all_orders(self):
  self.assertEqual(len(self.d['witnesses']),120)
  for r in self.d['witnesses']:
   self.assertEqual(r['result']['success'],6);self.assertEqual(r['result']['failed']+r['result']['bounded'],0)
 def test_cuts(self):
  self.assertEqual(len(self.d['cut_controls']),18)
  for r in self.d['cut_controls']:self.assertEqual(r['result']['success']+r['result']['bounded'],0)
 def test_shared(self):
  self.assertEqual(len(self.d['shared_screen']),72)
  for r in self.d['shared_screen']:self.assertEqual(r['result']['success'],0)
 def test_initial_dormancy(self):
  for tag in ('G','D'):
   u,t,m,r,e=build(INITIAL_KINDS,EDGE_BANK[tag],('gamma','delta','gamma','delta'),True)
   self.assertEqual(u.active_pairs(),[(1,2)])
   for pair in t:self.assertNotIn(pair,u.active_pairs())
if __name__=='__main__':unittest.main()
