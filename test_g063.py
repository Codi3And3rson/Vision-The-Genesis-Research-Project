import json,random,unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g063_inheritance import build,experiment

class TestG063(unittest.TestCase):
 def setUp(self):self.d=json.loads(Path('g063_results.json').read_text())
 def test_reproduction(self):self.assertEqual(json.loads(json.dumps(experiment())),self.d)
 def test_counts(self):
  for r in self.d['baselines']:
   self.assertEqual((r['success'],r['rejected_prefixes'],r['bounded']),(36**r['n'],0,0))
   self.assertEqual(r['examples']['success']['state']['tick'],11*r['n'])
  self.assertEqual(len(self.d['cuts']),len(build(2)[1]))
  self.assertTrue(all(r['success']==r['bounded']==0 and r['rejected_prefixes']>0 for r in self.d['cuts']))
 def test_replay(self):
  def replay(initial,log):
   u=Universe.from_state(initial)
   for event in log:
    pair=tuple(event['pair']);self.assertIn(pair,u.active_pairs());start=u.next_id
    self.assertEqual(u.rewrite(*pair),event['rule']);self.assertEqual(digest(u.state()),event['hash']);self.assertEqual(list(range(start,u.next_id)),event['born'])
   return u.state()
  for row in self.d['baselines']+self.d['cuts']:
   for e in row['examples'].values():self.assertEqual(replay(row['initial'],e['log']),e['state'])
  b=self.d['bypass'];self.assertEqual(replay(b['initial'],b['log'][:-1]),b['before_premature_receipt']);self.assertEqual(replay(b['initial'],b['log']),b['terminal_prefix'])
 def test_random_native_schedules(self):
  # Independent scheduler, no phase oracle or expected enabled set.
  for seed in range(64):
   rng=random.Random(seed);u,_,roles=build(8);first=u.next_id;receipts=0
   while u.active_pairs():
    p=rng.choice(u.active_pairs());i=receipts
    if i<8:
     t=first+8*i;r=roles['R'] if i==0 else t-2
     if r in p:
      st=roles['stages'][i];self.assertEqual(set(p),{r,t});self.assertEqual(u.agents[r],'gamma');self.assertEqual(u.agents[t],'delta')
      self.assertEqual([u.wires.get((r,j)) for j in (1,2)],[(c,0) for c in roles['cleaners'][i]])
      self.assertEqual([u.wires.get((t,j)) for j in (1,2)],[(st['L'],1),(st['c'],0)])
      for prev in roles['stages'][:i]:self.assertEqual(u.wires.get((prev['A'],1)),(prev['B'],1))
      receipts+=1
    u.rewrite(*p)
   self.assertEqual(receipts,8);self.assertEqual(u.tick,88)
   for st in roles['stages']:self.assertEqual(u.wires.get((st['A'],1)),(st['B'],1))
   r=first+62;self.assertEqual(u.agents[r],'gamma');self.assertEqual(u.wires[(r,0)],(roles['dock'],1))
   self.assertEqual([u.wires[(r,j)] for j in (1,2)],[(c,0) for c in roles['cleaners'][8]])
 def test_bypass(self):
  b=self.d['bypass'];u=Universe.from_state(b['before_premature_receipt']);self.assertIn(tuple(b['pair']),u.active_pairs())
  initial,_,roles=build(2,mode='bypass');st=roles['stages'][0]
  self.assertTrue(all(x in u.agents for x in (*roles['cleaners'][0],st['c'],st['L'],st['H'])))
  self.assertNotEqual(u.wires.get((st['A'],1)),(st['B'],1))
if __name__=='__main__':unittest.main()
