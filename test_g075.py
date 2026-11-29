import unittest,json
from pathlib import Path
from genesis_kernel import Universe,digest
from g075_fusion import audit,world,economy_screen
from g064_recurrence import canon
from g072_economy import world as prior
D=json.loads((Path(__file__).parent/'g075_results.json').read_text())
class TestG075(unittest.TestCase):
    def test_baselines(self):
        for x in D['baseline']:
            a=audit(x['n']);self.assertEqual(a['counts'],{'strict':160**x['n']});self.assertEqual(a['states'],x['states']);self.assertEqual(a['steps'],[20*x['n']]);self.assertEqual(a['peak'],7+14*x['n'])
    def test_literal(self):
        self.assertEqual(audit(1,literal=True)['counts'],{'strict':160})
    def test_controls(self):
        for x in D['controls']:
            a=audit(2,control=x['control'],limit=1000);self.assertEqual(a['counts'],x['counts']);self.assertNotIn('strict',a['counts'])
    def test_cuts(self):
        for x in D['cuts']:
            self.assertEqual(audit(1,cut=x['cut'],limit=1000)['counts'],x['counts'])
        self.assertEqual(sum('strict' in x['counts'] for x in D['cuts']),1)
    def test_trace_replay(self):
        for x in D['baseline']:
            u=Universe.from_state(x['initial']);e=x['examples']['strict'];n=x['n'];births=deaths=0
            for t in e['trace']:
                self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id;self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after']);births+=len(t['born']);deaths+=len(t['consumed'])
            self.assertEqual(u.state(),e['terminal']);self.assertEqual((births,deaths,len(u.agents)),(28*n,40*n,5+2*n));self.assertEqual(len(e['receipts']),n);self.assertEqual(len(e['bounds']),n);self.assertEqual(e['flags'],[])
    def test_topology_comparison(self):
        for n in (1,2):self.assertNotEqual(canon(world(n)[0]),canon(prior(n)[0]))
if __name__=='__main__':unittest.main()
