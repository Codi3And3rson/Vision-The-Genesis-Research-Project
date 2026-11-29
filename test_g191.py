import unittest
from g191_research import *
from g191_audit import two_agent_outputs

class TestG191(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g191_evidence.json');cls.ws=read('g064_results.json')['witnesses']
    def test_inverse_coverage(self):
        z=read('g191_inverse_audit.json');s=z['stats'];self.assertEqual(s['recovered'],s['split_recovered']+s['connected_recovered']);self.assertEqual(s['connected_recovered'],120);self.assertEqual(s['split_recovered'],528)
        for r in z['examples'].values():
            u=ready(r['initial']);u.rewrite(*r['pair']);b,_=invert(u,split=True);self.assertIn(canon(ready(r['initial'])),b)
    def test_banks(self):
        for w,expected in zip(self.ws,self.z['daughter_banks']):
            b,s=phase_bank(w);self.assertEqual(dict(size=len(b),**s),expected);self.assertGreater(s['waste_repair_admitted'],0)
    def test_controls(self):
        self.assertEqual(len(self.z['controls']),8)
        for r in self.z['controls']:
            u=ready(r['initial']);self.assertEqual(u.rewrite(*r['trace'][0]),r['rule']);self.assertEqual(len(components(u)),2)
            for p in r['trace'][1:]:u.rewrite(*p)
            self.assertEqual(u.state(),r['final']);D=ready(self.ws[r['daughter']]['initial']);self.assertEqual(canon(u),tuple(sorted(canon(D)+canon(D))))
    def test_no_claim_on_capped(self):
        self.assertEqual(len(self.z['rows']),27)
        for r in self.z['rows']:
            self.assertFalse(r['hits']);self.assertEqual(r['status']=='capped',bool(r['stats'].get('omitted')))
    def test_all_small_output_types_closed(self):
        for s in two_agent_outputs():
            u=ready(s);self.assertTrue(closed(u));self.assertEqual(len(components(u)),1)
    def test_continuations(self):
        a=read('g191_audit.json');self.assertEqual(len(a['continuations']),8)
        for r in a['continuations']:
            u=Universe.from_state(r['initial'])
            for p in r['trace']:u.rewrite(*p)
            self.assertEqual(u.state(),r['final'])
if __name__=='__main__':unittest.main()
