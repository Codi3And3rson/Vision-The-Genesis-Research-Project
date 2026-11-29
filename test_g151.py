import unittest,itertools,collections
from g151_demo import load,replay,normal_replay
from g151_diamond import check,RULES
from g151_local import check as local_check
from g144_conditional import MATCHES
from g143_guard import clone,cut
class G151(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows=load('g151_turnover.json')['rows'];cls.erase=load('g151_erasure.json')['rows']
 def test_catalogue(self):
  self.assertEqual(len(self.rows),150);self.assertEqual(sum(len(r['trials']) for r in self.rows),300)
  self.assertEqual(collections.Counter((r['split'],r['branch'],bool(r['retirement'])) for r in self.rows),{(1,0,True):40,(1,1,True):40,(1,2,True):40,(2,0,True):10,(2,1,True):10,(2,2,False):10})
  self.assertTrue(all(t['peak']<=t['bound'] and (t['extinct'] is not None)==bool(r['retirement']) for r in self.rows for t in r['trials']))
 def test_local(self):
  d=load('g151_local.json')['rows'];self.assertEqual(len(d),48);self.assertEqual(sum(x['orders'] for x in d),3840)
  for m in MATCHES:
   for bits in ((0,1,1,1),(0,0,1,1)):
    self.assertEqual(local_check(m,bits)['cut_pairs'],sum(bits[i]!=bits[j] for i,j in m))
 def test_native_diamonds(self):
  self.assertEqual(sum(x['fixtures'] for x in load('g151_diamond.json')['rows']),2304)
  for i,p in enumerate(itertools.product(RULES,repeat=2)):check(p,1510000+i*64)
 def test_erase(self):
  self.assertEqual(len(self.erase),222)
  for r in self.erase:
   self.assertEqual(r['reference']['hist'],r['alternate']['hist']);self.assertTrue(r['reference']['empty'] and r['alternate']['empty']);self.assertFalse(r['uncapped']['empty'])
  for r in self.erase[::17]:
   normal_replay(r['capped'],r['reference']);normal_replay(r['capped'],r['alternate']);u=clone(r['original']);cut(u,*map(tuple,r['wire']));normal_replay(u,r['uncapped'])
 def test_integrated_replay(self):
  seen=set()
  for r in self.rows:
   k=r['parent'],r['branch'],r['split']
   if k in seen:continue
   seen.add(k);z=replay(r,r['trials'][0]);self.assertEqual(z['final_parent_agents']==0,bool(r['retirement']))
  self.assertEqual(len(seen),30)
 def test_evidence(self):
  z=load('g151_verify.json');self.assertEqual(len(z['trials']),300);self.assertEqual(z['erasure_cases'],222);self.assertEqual(z['capped_steps'],41920);self.assertEqual(z['uncapped_steps'],9806)
if __name__=='__main__':unittest.main()
