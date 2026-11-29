import unittest
import g179_copy as c
import g179_supply as s
from g179_demo import demo,load,norm
from collections import Counter
class G179(unittest.TestCase):
    def test_copy_regeneration(self):self.assertEqual(norm(c.run()),load('g179_copy.json'))
    def test_all_predecessor_families(self):self.assertEqual(norm(s.local_audit()),load('g179_supply.json')['audit'])
    def test_two_ann_resource_plan(self):self.assertEqual(norm(s.two_ann_control()),load('g179_supply.json')['control'])
    def test_full_target_plans(self):
        z=load('g179_supply.json');total=Counter()
        for r,t in zip(z['rows'],load('g178_results.json')['rows']):
            u=s.clone(t['target']);v=s.plans(u,tuple(t['q']),t['K'],2);self.assertEqual(norm(v),{k:r[k] for k in v});total.update(v['stats'])
        self.assertEqual(dict(total),z['totals'])
    def test_certificate_replay(self):self.assertFalse(demo()['exact_reproduction'])
    def test_copy_is_not_parent_restoration(self):
        for r in load('g179_copy.json')['rows']:
            self.assertEqual(r['copies'],2**r['depth']);self.assertEqual(r['steps'],(2**r['depth']-1)*(r['n']+r['e']+r['f']));self.assertEqual(r['final_agents'],r['copies']*(r['n']+r['e']))
if __name__=='__main__':unittest.main()
