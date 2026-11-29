import unittest,hashlib,glob
from pathlib import Path
from g103_recurrence import *
from g103_polarity import small2,verify_polar_rules,polarized
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def rows(pattern):return [x for p in sorted(glob.glob(pattern)) for x in read(p)]
class G103(unittest.TestCase):
    def test_epsilon(self):self.assertEqual(epsilon_coverage(),read('g103_epsilon.json'))
    def test_polarity(self):self.assertEqual(verify_polar_rules(),{'gamma-delta':3363,'gamma-epsilon':315,'delta-epsilon':315})
    def test_small(self):
        a,c=small2();self.assertEqual(json.loads(json.dumps(a)),read('g103_small2.json')['rows']);self.assertEqual(c,read('g103_small2.json')['counts'])
        b=read('g103_small3.json');self.assertEqual(Counter(x['status'] for x in b),{'terminal':180,'polarized':140,'unresolved':80})
        for r in b:
            if r['status']=='unresolved':continue
            u=fresh(r['initial'])
            for p in r['pairs']:u.rewrite(*p)
            self.assertEqual(canon(u),canon(fresh(r['terminal'])))
            self.assertTrue(not u.active_pairs() if r['status']=='terminal' else polarized(u))
    def test_conversion(self):
        a=rows('g103_cores_*.json');self.assertEqual(len(a),230)
        for r in a:verify_path(r)
        self.assertEqual(sum(len(r['core']['agents'])==4 for r in a),87)
        for r in rows('g103_expanded_*.json'):verify_path(r['combined'])
    def test_carried(self):
        a=rows('g103_carried_*.json');self.assertEqual(len(a),230);self.assertEqual(sum(len(r['pairs']) for r in a),7023)
        for r in a+[x['carried'] for x in rows('g103_expanded_*.json')]:
            u=fresh(r['initial']);ks=[canon(u)];peak=len(u.agents)
            for p in r['pairs']:u.rewrite(*p);ks.append(canon(u));peak=max(peak,len(u.agents))
            i,j=r['repeat'];self.assertLess(i,j);self.assertEqual(ks[i],ks[j]);self.assertEqual(peak,r['peak'])
    def test_transport(self):
        cs=source_cycles();self.assertEqual(len(cs),230)
        a=read('g103_cores_0_50.json')+read('g103_cores_50_end.json')
        for i in range(0,230,10):
            r=a[i];self.assertIsNotNone(carry(r,cs[(r['group'],r['index'])])['repeat'])
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
