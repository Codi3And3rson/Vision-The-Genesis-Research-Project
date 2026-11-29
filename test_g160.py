import unittest
from g160_closure import *
from g160_saturation import audit_saturated
from g160_verify import replay
from g160_demo import demo
class G160(unittest.TestCase):
    def test_local_potential(self):
        z=load('g160_ports.json');self.assertEqual(json.loads(json.dumps(audit())),z['audit']);check_potential(z)
        for vs in z['audit']['signatures'].values():self.assertTrue(all(potential_delta3(v)<=3 for v in vs))
    def test_independent(self):self.assertEqual(json.loads(json.dumps(independent_audit())),load('g160_closure.json')['independent'])
    def test_bounds(self):
        self.assertEqual(new_bounds(),load('g160_closure.json')['bounds']);self.assertEqual([r['lower_bound'] for r in new_bounds()],[21,21,18,21,21]);self.assertEqual(new_bounds()[2]['mixed'],12)
    def test_saturation(self):self.assertEqual(audit_saturated(),load('g160_saturation.json')['local']);self.assertEqual(sum(load('g160_saturation.json')['controls']['stats'].values()),220)
    def test_multicut(self):
        z=load('g160_embed.json');self.assertEqual(sum(z['pattern_counts'].values()),3796);self.assertFalse(any(r['hits'] for r in z['growth']));self.assertTrue(all(r['hits'] for r in z['positive']));self.assertEqual(z['growth_checks'],load('g160_verify.json')['embed']['checks'])
    def test_replays(self):self.assertEqual(replay(),load('g160_verify.json')['replay'])
    def test_demo(self):
        z=demo();self.assertEqual(z['independent_components'],3);self.assertEqual(z['newborn_release_agents'],8);self.assertFalse(z['returning_constructor'])
if __name__=='__main__':unittest.main()
