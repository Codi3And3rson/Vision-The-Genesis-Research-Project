import unittest
from g173_demo import *
class G173(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=collect(False)
    def test_primary_cases(self):
        for k,n in [('redesign',36),('higher',24),('alternate',18)]:
            self.assertEqual(self.z['results'][k]['cases'],n);self.assertEqual(self.z['results'][k]['closed_negative'],n)
    def test_new_exclusions(self):
        r=self.z['results']['redesign'];self.assertEqual(r['propagation_passed'],17);self.assertEqual(r['compatibility_excluded'],36);self.assertEqual(r['multiplicity_excluded'],13)
    def test_short_native_audit(self):
        from g173_audit import run
        expected=load('g173_audit.json');self.assertEqual(norm(run()),expected)
    def test_joint_only_examples(self):
        for x in load('g173_audit.json')['examples']:
            R=clone(x['root']);P=clone(x['target']);C=Constraints(R,P,x['K']);A=Compatibility(C);d={freeze(k):v for k,v in x['demands']}
            for k,v in d.items():
                z=A.check({k:v});self.assertEqual(z['status'],'reachable');replay(C,R,z)
            self.assertEqual(A.check(d)['status'],'excluded')
    def test_cap_is_not_exclusion(self):
        x=load('g173_audit.json')['examples'][0];C=Constraints(clone(x['root']),clone(x['target']),x['K']);A=Compatibility(C);self.assertEqual(A.check({freeze(k):v for k,v in x['demands']},0)['status'],'capped')
    def test_replay_exclusions(self):
        for k,v in collect(True)['results'].items():self.assertEqual(v['exclusion_rechecks']+v.get('full_solver_cases',0),v['cases'])
if __name__=='__main__':unittest.main()
