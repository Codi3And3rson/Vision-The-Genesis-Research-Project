import json,unittest,random
from pathlib import Path
from g153_recycle import run
from g153_postpone import postpone,fixture
from g153_demo import replay_motif
from g143_guard import clone
from g134_demo import mapped
ROOT=Path(__file__).resolve().parent
def load(n):return json.loads((ROOT/n).read_text())
class G153(unittest.TestCase):
 def test_all_orientations(self):
  for i in (1,2):
   for j in (1,2):
    r=run(i,j,(1,2,4,8));self.assertEqual(r['peak'],20);self.assertEqual(len(r['final']['agents']),4)
 def test_postponement_arbitrary(self):
  rng=random.Random(15391)
  for i in range(128):
   r,t=fixture(rng,i);s=postpone(r,t,True);self.assertEqual(s['postponed_final'],s['reference_final']+2*s['epsilon_annihilations']);self.assertEqual(s['postponed_binary'],s['reference_binary']+s['binary_erasures'])
 def test_inherited_postponement_counts(self):
  z=load('g153_postpone.json');self.assertEqual(len(z['rows']),822);self.assertEqual(len(z['fixtures']),1024)
  for r in z['rows']+z['fixtures']:
   self.assertTrue(r['completed']);self.assertEqual(r['reference_final'],r['final_population']);self.assertEqual(r['postponed_binary'],r['reference_binary']+r['binary_erasures']);self.assertEqual(r['postponed_final'],r['reference_final']+2*r['epsilon_annihilations'])
 def test_cascade_replay(self):
  row=next(r for r in load('g152_cascade.json')['rows'] if r['kind']=='matched_copy' and len(r['stages'])==6 and r['branches'][0]==0);r=postpone(row['root'],row['trials'][1]['trace'],True);self.assertGreater(r['binary_erasures'],0);self.assertEqual(r['reference_final'],r['final_population'])
 def test_motif_replays(self):
  z=load('g153_motifs.json');rows=[r for r in z['rows'] if r['status']=='renewed'];self.assertEqual(len(rows),51)
  for r in rows:
   self.assertEqual(replay_motif(r),r['replay'])
 def test_all_delta(self):
  a=load('g153_motifs.json')['all_delta'];self.assertTrue(all(x=='delta' for q in a['first_six_or_three'] for x in q));self.assertEqual(replay_motif(a,8),a['replay'])
 def test_constructor_exact_replay(self):
  for r in load('g153_recycle.json')['rows']:
   u=clone(r['root']);p=len(u.agents)
   for q in r['trace']:u.rewrite(*q);p=max(p,len(u.agents))
   self.assertEqual(u.state(),r['final']);self.assertEqual(p,r['peak'])
