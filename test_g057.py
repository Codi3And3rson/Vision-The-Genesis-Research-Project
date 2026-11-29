import unittest,json,hashlib
from pathlib import Path
from g057_search import search
from g057_followup import search as follow
from g057_audit import audit
class G057(unittest.TestCase):
 def setUp(self):
  self.d=json.loads(Path('g057_search.json').read_text());self.f=json.loads(Path('g057_followup.json').read_text());self.a=json.loads(Path('g057_audit.json').read_text())
 def test_foundation(self):
  self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
 def test_search_reproduction(self):
  self.assertEqual(json.loads(json.dumps(search())),self.d)
 def test_followup_reproduction(self):
  self.assertEqual(json.loads(json.dumps(follow(self.d['hits']))),self.f)
 def test_partial_not_success(self):
  self.assertEqual(self.d['clean_both'],0);self.assertEqual(self.f['clean_both'],0)
  self.assertEqual(len(self.d['hits']),9)
  for p in self.d['hits']:self.assertNotEqual(p['G'][2],p['D'][2])
 def test_causal_counterexamples(self):
  for row in self.a:self.assertTrue(any(v['dirty_delivery'] for y in row.values() for v in y.values()))
  self.assertEqual(json.loads(json.dumps(audit(self.d['hits'][6],'gamma',False))),self.a[6]['gamma']['False'])
 def test_audit_totals(self):
  rows=[v for x in self.a for y in x.values() for v in y.values()];self.assertEqual(len(rows),36);self.assertEqual(sum(v['terminal'] for v in rows),40428);self.assertEqual(sum(v['bounded'] for v in rows),9)
if __name__=='__main__':unittest.main()
