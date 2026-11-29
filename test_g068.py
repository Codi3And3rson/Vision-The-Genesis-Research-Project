import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g068_regenerate import world,audit
from g068_screen import search
from g066_exchange import loop,induced
from g064_recurrence import verify_mapping
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'g068_results.json').read_text())
class TestG068(unittest.TestCase):
 def test_baselines(self):
  for x in D['baseline']:
   y=audit(x['n']);self.assertEqual(y['counts'],{'strict':8**x['n']});self.assertEqual(y['states'],15*x['n']+1);self.assertEqual(y['steps'],[12*x['n']]);self.assertEqual(y['counts'],x['counts'])
 def test_controls(self):
  for x in D['cuts']+D['bypasses']:
   y=audit(x['n'],x['cut'],x['bypass']);self.assertEqual(y['counts'],x['counts'])
  self.assertEqual([x['cut'] for x in D['cuts'] if x['counts'].get('strict')],[21,25])
  self.assertEqual(sum((Counter(x['counts']) for x in D['cuts']),Counter()),{'strict':128,'terminal_reject':963})
  self.assertTrue(all(not x['counts'].get('strict') for x in D['bypasses']))
 def test_native_replay(self):
  for x in D['baseline']+D['cuts']+D['bypasses']:
   for e in x['examples'].values():
    u=Universe.from_state(x['initial'])
    for t in e['trace']:
     self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id;self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
    self.assertEqual(u.state(),e['terminal'])
 def test_role_relative_restoration(self):
  for x in D['baseline']:
   u=Universe.from_state(x['initial']);r=x['roles'];e=x['examples']['strict'];target=induced(u,{r['core'],r['source']});j=0;old={r['core'],r['source']}
   for t in e['trace']:
    u.rewrite(*t['pair'])
    if set(t['pair'])==set(r['stages'][j]['finish']):
     c,s=e['cores'][j+1],e['sources'][j+1];self.assertTrue(verify_mapping(target,induced(u,{c,s}),{r['core']:c,r['source']:s}));self.assertFalse(old&set(u.agents));self.assertFalse({c,s}&set(a for a,_ in x['initial']['agents']));self.assertEqual(u.wires.get((c,0)),(r['stages'][j+1]['token'],0) if j+1<x['n'] else None);self.assertEqual(u.wires.get((s,0)),(r['stages'][j+1]['ready'][0],2) if j+1<x['n'] else None);old={c,s};j+=1
   self.assertEqual(j,x['n'])
 def test_resource_accounting(self):
  for x in D['baseline']:
   n=x['n'];e=x['examples']['strict'];self.assertEqual(len(x['initial']['agents']),16*n+2);self.assertEqual(len(e['terminal']['agents']),4*n+2);self.assertEqual(sum(len(t['born']) for t in e['trace']),12*n);self.assertEqual(sum(len(t['consumed']) for t in e['trace']),24*n);self.assertEqual(x['peak'],16*n+4);u,r=world(n);self.assertEqual(u.active_pairs(),[(r['core'],r['stages'][0]['token'])])
 def test_small_screen(self):
  a=json.loads((ROOT/'g068_screen.json').read_text())
  for n in (1,2,3):
   self.assertEqual(search(n)['counts'],a[n-1]['counts'])
  self.assertEqual(sum(x['counts']['designs'] for x in a),133309)
if __name__=='__main__':unittest.main()
