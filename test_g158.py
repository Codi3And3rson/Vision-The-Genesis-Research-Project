import unittest
from g158_inverse import *
from g158_donation import bounds
from g158_bypass import verify_case
from g158_demo import demo
from g158_audit import run as audit_run
class G158(unittest.TestCase):
    def test_inverse_audit(self):self.assertEqual(audit_run()['stats'],load('g158_audit.json')['stats'])
    def test_native_donor_controls(self):
        rows=load('g158_donation.json')['rows'];self.assertEqual(len(rows),140)
        for r in rows:
            u=clone(r['root']);initial=set(u.agents)
            for p in r['trace']:u.rewrite(*p);self.assertLessEqual(len(u.agents),r['bound'])
            self.assertEqual(u.state(),r['final']);self.assertEqual(set(u.agents)&initial,set(r['donor_ids']));self.assertEqual(len(components(u)),2)
    def test_bypass(self):
        rows=[r for r in load('g158_donation.json')['rows'] if r['old']==12];self.assertEqual(len(rows),20)
        self.assertEqual(sum(verify_case(r)['checks'] for r in rows),458)
    def test_search(self):
        for f,n in [('g158_search.json',5040),('g158_bridge.json',5184)]:
            z=load(f);self.assertEqual(z['stats']['reject_wire'],n);self.assertFalse(z['nonrejections'])
    def test_bounds(self):self.assertEqual([r['minimum_preexisting_daughter_edges'] for r in bounds()],[19,19,14,15,19])
    def test_demo(self):self.assertFalse(demo()['returning_emitter_found'])
    def test_controls(self):
        z=load('g158_controls.json')['stats'];self.assertEqual(z['pinned_native'],142);self.assertEqual(z['native_connected'],122);self.assertEqual(z['partial'],20)
if __name__=='__main__':unittest.main()
