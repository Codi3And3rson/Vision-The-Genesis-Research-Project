import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g074_gated import audit,world
D=json.loads((Path(__file__).parent/'g074_results.json').read_text())
class TestG074(unittest.TestCase):
    def test_baseline(self):
        for x in D['baseline']:
            a=audit(x['n'],x['integrated']);self.assertEqual(a['counts'],{'strict':(400 if x['integrated'] else 20)**x['n']});self.assertEqual(a['states'],x['states']);self.assertEqual(a['steps'],[(23 if x['integrated'] else 11)*x['n']])
    def test_literal(self):
        for b,n in ((False,2),(True,1)):
            self.assertEqual(audit(n,b,literal=True)['counts'],{'strict':400})
    def test_relays(self):
        for x in D['relay_variant']:
            b=x['integrated'];n=x['n'];a=audit(n,b,compact=False);c=audit(n,b)
            self.assertEqual(a['counts'],c['counts']);self.assertEqual(len(a['initial']['agents'])-len(c['initial']['agents']),2*n);self.assertEqual(a['steps'][0]-c['steps'][0],n)
    def test_controls(self):
        for x in D['controls']:
            a=audit(x['n'],x['integrated'],x['control'],limit=2000);self.assertEqual(a['counts'],x['counts']);self.assertNotIn('strict',a['counts'])
    def test_cuts(self):
        for x in D['cuts']:
            a=audit(x['n'],x['integrated'],cut=x['cut'],limit=2000);self.assertEqual(a['counts'],x['counts'])
        self.assertEqual(sum('strict' in x['counts'] for x in D['cuts']),2)
    def test_trace_replay(self):
        for x in D['baseline']+D['relay_variant']:
            u=Universe.from_state(x['initial']);e=x['examples']['strict'];initial=len(u.agents);births=deaths=0
            for t in e['trace']:
                self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id;self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after']);births+=len(t['born']);deaths+=len(t['consumed'])
            self.assertEqual(u.state(),e['terminal']);self.assertEqual(initial+births-deaths,len(u.agents));self.assertEqual(len(e['receipts']),x['n']);self.assertEqual(len(e['bounds']),x['n']);self.assertEqual(e['flags'],[])
if __name__=='__main__':unittest.main()
