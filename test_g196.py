import unittest
from g196_audit import *

class G196(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=read('g196_profiles.json');cls.a=read('g196_audit.json');cls.s=read('g196_search.json')['rows']
    def test_balance(self):
        a=(6,6,0);b=(8,8,0)
        self.assertEqual(balance(a,b),6);self.assertEqual(balance(a,b,waste=1),10);self.assertEqual(balance(a,b,connected=2),10)
        self.assertEqual(audit_balance(),self.a['balance'])
    def test_profiles(self):
        self.assertEqual(len(self.p['rows']),344);self.assertEqual(len({signature(r) for r in self.p['rows']}),141)
        for r in self.p['rows'][::41]:
            x=profile(r);self.assertEqual(json.loads(json.dumps(x)),{k:v for k,v in r.items() if k not in ('group','index')})
    def test_split_branches(self):
        self.assertEqual(len(self.a['occurrences']),25)
        b=self.a['branches'];self.assertEqual(Counter(r['status'] for r in b),{'extinct':1,'unresolved':21,'renewing':10,'nonempty_normal':1})
        for r in b:
            if r['recurrence']:
                c=r['recurrence'];v=Universe.from_state(c['initial']);old=set(v.agents)
                for p in c['trace']:v.rewrite(*p);self.assertEqual(len(components(v)),1)
                self.assertEqual(v.state(),c['final']);self.assertFalse(old&set(v.agents));self.assertEqual(canon(v),canon(ready(c['initial'])))
    def test_shared(self):
        self.assertEqual(len(self.a['shared']),22)
        for r in self.a['shared']:
            v=Universe.from_state(r['initial'])
            for p in r['trace']:v.rewrite(*p)
            self.assertEqual(v.state(),r['final'])
        self.assertEqual(json.loads(json.dumps(shared_continuation(self.p,self.a))),self.a['shared'])
    def test_cw_controls(self):
        for r,kind in zip(self.s[-2:],('C','W')):
            self.assertTrue(any(h['kind']==kind and h['prefix']==0 for h in r['hits']))
            x=search_case(ready(r['initial']),ready(r['target']),r['budget'],r['cap'],r['label'],r['index']);self.assertEqual(json.loads(json.dumps(x)),r)
    def test_caps(self):
        self.assertEqual(len(self.s[:-2]),8)
        for r in self.s[:-2]:self.assertEqual(r['status'],'capped');self.assertFalse(r['hits']);self.assertGreater(r['forward']['omitted'],0)

if __name__=='__main__':unittest.main()
