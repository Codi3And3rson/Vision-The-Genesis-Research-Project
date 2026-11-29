import unittest
from g157_inverse import *
from g157_older import older
from g157_precursor import Partial
from g157_directed import allocation
from g156_alt import alt_solve
from g156_lineage import admissible
class G157(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=clone(load('g136_cores.json')['rows'][2]['min_state']);cls.rows=load('g157_264.json')['rows']
    def test_exhaustive_counts(self):
        a=self.rows[0];self.assertTrue(a['exhaustive']);self.assertEqual(a['prior_admissible'],106816);self.assertEqual(len(a['examples']),35);self.assertEqual(a['stats']['admitted'],35)
        b=load('g157_verify.json')['independent'];self.assertEqual((b['partitions'],b['admitted']),(106816,35))
        for p in a['examples']:self.assertTrue(check(self.d,[{int(j):a for j,a in g.items()} for g in p],12,collections.Counter()))
    def test_older_bound(self):
        self.assertEqual([older(self.d,m)['minimum_older_relaxed'] for m in (8,10,12)],[5,1,0])
        for r in load('g136_cores.json')['rows']:
            d=clone(r['min_state']);row=next(z for z in load('g157_older.json')['rows'] if z['id']==r['id']);self.assertEqual([older(d,z['M']) for z in row['rows']],row['rows'])
    def test_directed_skeleton(self):
        rng=random.Random(157123)
        for row in self.rows:
            for p in row['examples']:
                order,a,dm=allocation(self.d,p,row['M'],rng);self.assertTrue(admissible(self.d,dm,order,a));st,ev,m,o=build(order,a);out={x:o[s] for x,s in dm.items()};z=solve(st,ev,m,out,self.d);self.assertTrue(z['status'].startswith('contradiction'));self.assertEqual(alt_solve(st,ev,m,out,self.d),z['status'])
    def test_native_precursors(self):
        z=load('g157_precursor.json');self.assertEqual(len(z['rows']),160)
        for r in z['rows']:
            u=clone(r['root']);initial=set(u.agents)
            for p in r['trace']:u.rewrite(*p)
            self.assertEqual(u.state(),r['final']);self.assertEqual(len(set(u.agents)&initial),r['old']);self.assertTrue(verify_mapping(self.d,u,{int(a):b for a,b in r['mapping'].items()}));self.assertEqual(len(r['trace']),3*len(r['groups']))
            for p in r['continuation']:u.rewrite(*p);self.assertTrue(12<=len(u.agents)<=52)
    def test_mark_audit(self):
        from g157_verify import audit
        s=collections.Counter()
        for r in load('g155_birth.json')['rows']:
            audit(r['root'],r['trace'],r['final'],s)
            for t in r['trials']:audit(r['root'],t['trace'],t['final'],s)
        self.assertEqual(dict(s),load('g157_verify.json')['audit'])
    def test_all_coverage(self):
        z=load('g157_all.json');self.assertEqual([r['partitions'] for r in z['rows']],[35,86]);self.assertEqual(z['stats']['independent_rechecks'],6050);self.assertFalse(z['noncontradictions'])
if __name__=='__main__':unittest.main()
