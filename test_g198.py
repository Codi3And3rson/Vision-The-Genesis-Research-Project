import unittest
from g198_audit import *
from g198_union import union_test

class G198(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=[x for name in ('g198_recovery.json','g198_deep.json') for r in read(name)['rows'] for x in r['rows']]
    def test_quota_equations(self):
        for r in read('g197_evidence.json')['rows']:
            a,b=species(ready(r['case']['A'])),species(ready(r['case']['parent']))
            expected=set()
            for m in range(41):
                for g in range(41-m):
                    for d in range(41-m-g):
                        if (a[0]+m-2*g,a[1]+m-2*d,0)==b:expected.add((m,g,d))
            self.assertEqual(set(quotas(a,b,40)),expected)
    def test_frontier_and_reverse_replay(self):
        for x in self.rows[::17]:
            f=x['frontier'];v,reg=frontier(ready(f['initial']),f['quota'],2400,3600)
            self.assertEqual(f,v);self.assertEqual(audit_frontier(f),len(f['events']))
    def test_exact_control(self):
        self.assertEqual(json.loads(json.dumps(controls())),read('g198_audit.json')['controls'])
    def test_full_exclusion_accounting(self):
        union={(r['profile'],tuple(r['quota'])):r['result'] for r in read('g198_union.json')['rows']};self.assertEqual(len(union),11)
        for name in ('g198_recovery.json','g198_deep.json'):
            for r in read(name)['rows']:
                for x in r['rows']:
                    f=x['frontier'];self.assertEqual(f['status'],'saturated');self.assertEqual(propagate(f),x['propagation'])
                    if x['status']=='capped':
                        got=union_test(f,x['propagation']);self.assertEqual(got,union[r['profile'],tuple(f['quota'])]);self.assertEqual(got['status'],'quota_impossible')
                    else:self.assertEqual(x['status'],'bounded_negative')
    def test_union_independent_small(self):
        rng=random.Random(198443)
        for trial in range(180):
            m=rng.randrange(1,9);ng=rng.randrange(1,7);nd=rng.randrange(1,7);n=m+ng+nd
            deps=[0]*m+[rng.randrange(1<<m) for _ in range(ng+nd)];q=[rng.randrange(m+1),rng.randrange(ng+1),rng.randrange(nd+1)]
            rm=[(1<<m)-1,((1<<ng)-1)<<m,((1<<nd)-1)<<(m+ng)];mandatory=rng.randrange(1<<m);av=(1<<n)-1
            f=dict(status='saturated',quota=q,deps=[hex(x) for x in deps],rule_masks=[hex(x) for x in rm]);pr=dict(status='open',available_mask=hex(av),mandatory_mask=hex(mandatory))
            expected=any(mask&mandatory==mandatory and mask.bit_count()<=q[0] and sum(d&~mask==0 for d in deps[m:m+ng])>=q[1] and sum(d&~mask==0 for d in deps[m+ng:])>=q[2] for mask in range(1<<m))
            got=union_test(f,pr);self.assertEqual(got['status'],'relaxed_feasible' if expected else 'quota_impossible')
    def test_caps_never_negative(self):
        A=ready(read('g197_evidence.json')['rows'][0]['case']['A']);f,reg=frontier(A,(30,20,20),cap=0,popcap=10000);self.assertEqual(f['status'],'capped');self.assertTrue(any(x['eligible'] for x in f['blocked']))
        self.assertEqual(len(self.rows),209)

if __name__=='__main__':unittest.main()
