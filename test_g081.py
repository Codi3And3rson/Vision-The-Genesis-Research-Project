import unittest,json
from collections import Counter
from g081_handoff import *
from g081_chain import audit_chain
from g080_encodings import audit as two_audit
from g077_synthesis import calibration
from g076_boundary import audit as parent_audit
D=json.loads((ROOT/'g081_results.json').read_text())
class TestG081(unittest.TestCase):
    def test_three_packet_search(self):
        r=search(candidates3(),limit=250)
        self.assertEqual(r['summary'],D['summaries']['g081_search3.json'])
        self.assertEqual(json.loads(json.dumps(r)),json.loads((ROOT/'g081_search3.json').read_text()))
    def test_sample_replay(self):
        for name,limit in [('g081_search5.json',250),('g081_search7.json',200)]:
            d=json.loads((ROOT/name).read_text());rows=d['rows'];self.assertEqual(len(rows),d['summary']['configurations'])
            for r in rows[::max(1,len(rows)//32)]:
                u,f,_=build(r['kinds'],[tuple(map(tuple,e)) for e in r['edges']]);a=audit(u,f,limit)
                self.assertEqual(a['counts'],r['counts']);self.assertEqual(a['states'],r['states'])
    def test_two_role_search(self):
        from g081_two_role import run
        self.assertEqual(json.loads(json.dumps(run())),json.loads((ROOT/'g081_two_role.json').read_text()))
    def test_chain_literal(self):
        for n,expected in [(1,{'strict':2}),(2,{'terminal_only':18}),(3,{'terminal_only':280})]:
            self.assertEqual(audit_chain(n,literal=True)['counts'],expected);self.assertEqual(audit_chain(n)['counts'],expected)
    def test_chain_replay(self):
        for a in D['chain']:
            r=audit_chain(a['n'],limit=10000);self.assertEqual(r['counts'],a['counts']);self.assertEqual(r['states'],a['states'])
            for ex in a['examples'].values():
                u=Universe.from_state(a['initial'])
                for step in ex['trace']:self.assertEqual(native_step(u,tuple(step['pair'])),step)
                self.assertEqual(u.state(),ex['terminal'])
    def test_calibration_and_baseline(self):
        self.assertEqual(two_audit(calibration(),literal=True)['counts'],{'strict':10})
        for r in D['baseline']:
            a=parent_audit(r['n']);self.assertEqual(a['counts'],{'strict':400**r['n']});self.assertEqual(a['states'],r['states'])
if __name__=='__main__':unittest.main()
