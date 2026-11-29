import unittest,json,hashlib
from pathlib import Path
import g058_barrier as g
class TestG058(unittest.TestCase):
 def test_controls(self):
  c=g.controls()
  for modes in c.values():
   for r in modes.values():
    self.assertEqual(r['success'],6);self.assertEqual(r['failed'],0);self.assertFalse(r['bounded'])
 def test_free(self):
  self.assertEqual(json.loads(json.dumps(g.search())),json.loads(Path('g058_results.json').read_text()))
 def test_intercept(self):
  self.assertEqual(json.loads(json.dumps(g.intercept_search())),json.loads(Path('g058_intercept.json').read_text()))
 def test_archives(self):
  for name,expected in [('g058_results.json',312),('g058_intercept.json',72)]:
   d=json.loads(Path(name).read_text());self.assertEqual(d['designs'],expected);self.assertEqual(d['both_symbols'],0)
 def test_kernel(self):
  self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
