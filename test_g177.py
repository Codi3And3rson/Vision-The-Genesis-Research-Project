import unittest
from g177_demo import *
class G177(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load('g177_results.json')['rows'];cls.audits=load('g177_audit.json')['rows']
    def test_unique(self):self.assertEqual(len({canon(clone(r['root'])) for r in self.rows}),12)
    def test_ledger(self):
        for r in self.rows:
            P=clone(r['root']);v,q,k=ledger_trace(P,r['trace']);self.assertEqual(v.state(),r['final']);self.assertEqual(list(q),r['quota']);self.assertEqual(k,r['K']);self.assertFalse(r['returning'])
    def test_daughters(self):
        D=clone(phase_states()[0][31])
        for r in self.rows:
            O=set(r['daughter_ids']);v=clone(r['final']);self.assertIn(O,components(v));u=sub(v,O);self.assertEqual(canon(u),canon(D))
            for p in r['continuation']:u.rewrite(*p);self.assertTrue(12<=len(u.agents)<=52)
            self.assertEqual(u.state(),r['continuation_final']);self.assertFalse(O&set(u.agents))
    def test_policy_budgets(self):
        for r in self.rows:
            for z in r['policies'].values():self.assertEqual(z['stats']['attempts'],81);self.assertFalse(z['complete']);self.assertTrue(z['upper'] is None or z['lower']<=z['upper'])
    def test_audit(self):
        self.assertEqual(len(self.audits),23)
        for r in self.audits:
            for z in r['policies'].values():self.assertTrue(z['complete']);self.assertEqual(z['upper'],r['expected']);self.assertEqual(z['lower'],r['expected'])
    def test_demo(self):self.assertEqual(demo()['stats']['endpoint_regenerations'],24)
if __name__=='__main__':unittest.main()
