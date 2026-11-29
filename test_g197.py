import unittest
from g197_audit import *

class G197(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=read('g197_evidence.json');cls.a=read('g197_audit.json');cls.e=read('g197_extended.json')
    def test_cases_and_replay(self):
        cs=cases();self.assertEqual(len(cs),22)
        self.assertEqual(Counter(c['sibling_status'] for c in cs),{'renewing':21,'nonempty_normal':1})
        for c,r in zip(cs,self.z['rows']):
            self.assertEqual(c,r['case']);self.assertEqual(verify_sibling(c),r['sibling'])
    def test_causal_control(self):
        for r in self.z['rows']:
            self.assertEqual(causal_prefix(r['case'],'reverse')['rounds'],len(r['case']['split_rounds']))
    def test_fair_horizon(self):
        for r in self.z['rows'][::5]:
            c=r['case'];self.assertEqual(fair_probe(ready(c['A']),len(c['split_rounds'])),r['fair'])
    def test_unpruned_controls(self):
        self.assertEqual(controls(),self.a['controls'])
    def test_recovery_and_inverse(self):
        r=self.z['rows'][0];c=r['case'];P=ready(c['parent']);x,b=recover(ready(c['A']),P,12,240,'component');self.assertEqual(x,r['search'][1]);self.assertEqual(inverse_match(P,b,12),r['inverse'])
    def test_no_cap_misclassified(self):
        e={r['profile']:r['search'] for r in self.e['rows']}
        for r in self.z['rows']:
            c=r['case'];x=r['search'][1];closed=x['status']=='bounded_negative' or e.get(c['profile'],{}).get('status')=='bounded_negative'
            self.assertTrue(closed or r['fair']['excluded_through']>=12)
            if x['status']=='bounded_negative':self.assertFalse(x['stats'].get('omitted'))

if __name__=='__main__':unittest.main()
