import unittest,collections,itertools
from g151_turnover import load
from g152_demo import replay
from g152_cascade import transform
from g143_guard import clone,wires
class G152(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.rows=load('g152_cascade.json')['rows'];cls.survey=load('g152_survey.json');cls.audit=load('g152_verify.json')
 def test_survey(self):
  self.assertEqual(len(self.survey['rows']),90);self.assertEqual(len(self.survey['retiregood']),4);self.assertFalse(self.survey['good']);self.assertEqual(sum(len(x['branches']) for x in self.survey['rows']),270)
 def test_catalogue(self):
  self.assertEqual(len(self.rows),39);self.assertEqual(collections.Counter(r['kind'] for r in self.rows),{'matched_copy':12,'matched_transform':12,'recurrent_template_chain':15});self.assertEqual(sum(len(r['trials']) for r in self.rows),78)
 def test_permutation(self):
  for p in itertools.permutations(range(4)):self.assertEqual({transform(b,p) for b in range(3)},{0,1,2})
  for r in self.rows:
   for i,s in enumerate(r['stages']):self.assertEqual(transform(r['branches'][i],s['perm']),r['branches'][i+1])
 def test_dependencies(self):
  for r in self.rows:
   u=clone(r['root']);d={tuple(q):{tuple(p) for p in z} for q,z in r['dependencies']};self.assertEqual(len(d),6*len(r['stages']))
   for i,s in enumerate(r['stages']):
    for a,b in s['taps']:
     if i:self.assertNotIn((a,b),u.active_pairs());self.assertEqual(len(d[a,b]),1)
     else:self.assertIn((a,b),u.active_pairs());self.assertFalse(d[a,b])
 def test_turnover(self):
  for r in self.rows:
   self.assertTrue(all(s['normalization']['empty'] for s in r['stages']))
   for t in r['trials']:self.assertLessEqual(t['peak'],r['bound']);self.assertTrue(all(isinstance(n,int) for n in t['extinction']));self.assertEqual(len(t['trace'])-t['finish'],128)
 def test_replay(self):
  for r in self.rows[::7]:replay(r,r['trials'][1])
 def test_audit(self):
  self.assertEqual(len(self.audit['trials']),78);self.assertEqual(self.audit['matched_root_comparisons'],24);self.assertEqual(sum(self.audit['survey']['stats']['bare_'+s] for s in ('bounded','terminal','growth')),270)
if __name__=='__main__':unittest.main()
