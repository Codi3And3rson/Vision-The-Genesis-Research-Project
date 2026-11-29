import unittest,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g061_successor import experiment,build
class TestG061(unittest.TestCase):
 def test_reproduction(self):
  self.assertEqual(json.loads(json.dumps(experiment())),json.loads(Path('g061_results.json').read_text()))
 def test_replay(self):
  d=json.loads(Path('g061_results.json').read_text())
  for row in [d['baseline'],d['single_use'],d['no_second']]+d['cuts']:
   for example in row['examples'].values():
    u=Universe.from_state(row['initial'])
    for e in example['log']:
     pair=tuple(e['pair']);self.assertIn(pair,u.active_pairs());start=u.next_id
     self.assertEqual(u.rewrite(*pair),e['rule']);self.assertEqual(digest(u.state()),e['hash']);self.assertEqual(list(range(start,u.next_id)),e['born'])
    self.assertEqual(u.state(),example['state'])
 def test_counts(self):
  d=json.loads(Path('g061_results.json').read_text());b=d['baseline']
  self.assertEqual((b['success'],b['rejected'],b['bounded'],b['early_second']),(45144,0,0,16632))
  self.assertEqual(len(d['cuts']),21)
  self.assertTrue(all(r['success']==r['bounded']==0 for r in d['cuts']+[d['single_use'],d['no_second']]))
 def test_native_successor(self):
  d=json.loads(Path('g061_results.json').read_text())['baseline'];u=Universe.from_state(d['initial']);p=q=None
  for e in d['examples']['success']['log']:
   pair=tuple(e['pair']);start=u.next_id
   if 7 in pair:p,q=start,start+1;self.assertEqual(e['rule'],'gamma-delta')
   u.rewrite(*pair)
  self.assertNotIn(7,u.agents);self.assertNotIn(p,u.agents);self.assertEqual(u.agents[q],'delta');self.assertEqual(u.wires[q,1],(q,2));self.assertEqual(u.wires[19,1],(q,0))
if __name__=='__main__':unittest.main()
