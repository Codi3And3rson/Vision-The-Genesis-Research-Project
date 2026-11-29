import json,unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g062_restore import experiment,build
class TestG062(unittest.TestCase):
 def test_reproduction(self):
  self.assertEqual(json.loads(json.dumps(experiment())),json.loads(Path('g062_results.json').read_text()))
 def test_counts(self):
  d=json.loads(Path('g062_results.json').read_text());b=d['baseline'];c=d['bypass']
  self.assertEqual((b['success'],b['rejected'],b['bounded'],b['early_terminal']),(648648,0,0,0))
  self.assertEqual((c['success'],c['early_terminal']),(648648,981288))
  self.assertEqual(len(d['cuts']),len(build()[1]))
  self.assertTrue(all(r['success']==r['bounded']==r['early_terminal']==0 for r in d['cuts']))
 def test_replay(self):
  d=json.loads(Path('g062_results.json').read_text())
  for row in [d['baseline'],d['bypass']]+d['cuts']:
   for e in row['examples'].values():
    u=Universe.from_state(row['initial'])
    for step in e['log']:
     pair=tuple(step['pair']);self.assertIn(pair,u.active_pairs());start=u.next_id
     self.assertEqual(u.rewrite(*pair),step['rule']);self.assertEqual(digest(u.state()),step['hash']);self.assertEqual(list(range(start,u.next_id)),step['born'])
    self.assertEqual(u.state(),e['state'])
 def test_records(self):
  d=json.loads(Path('g062_results.json').read_text())['baseline'];u=Universe.from_state(d['examples']['success']['state']);self.assertEqual(u.wires[25,1],(26,1));self.assertEqual(u.wires[27,1],(28,1));self.assertFalse(u.active_pairs())
if __name__=='__main__':unittest.main()
