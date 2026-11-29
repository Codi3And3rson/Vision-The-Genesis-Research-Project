import unittest,hashlib,json
from pathlib import Path
from g124_routes import analyse,experiment as routes_experiment,read,clone,transition,oriented,edges,passive,mixed_cycle
from g124_local import experiment as local_experiment
from g124_closure import experiment as closure_experiment,closure

def plain(x):return json.loads(json.dumps(x))
class G124(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local_exhaustion(self):self.assertEqual(plain(local_experiment()),read('g124_local.json'))
    def test_route_replay(self):self.assertEqual(plain(routes_experiment()),read('g124_routes.json'))
    def test_finite_counterexample(self):
        c=read('g124_routes.json')['examples']['clean'];u=clone(c['initial']);self.assertFalse(passive(u)[0]);self.assertFalse(mixed_cycle(u))
        v,z=transition(u,c['trace'][0]);self.assertEqual(z['rule'],'delta-delta');self.assertNotIn((3,4),u.active_pairs());self.assertIn((3,4),v.active_pairs());self.assertIn(((3,0),(4,0)),z['outputs']);self.assertTrue(oriented(v,((3,0),(4,0))))
        self.assertFalse(passive(v)[0]);self.assertFalse(mixed_cycle(v))
        for i,p in enumerate(c['trace'][1:],1):
            v.rewrite(*p);self.assertFalse(mixed_cycle(v))
            if i==1:self.assertFalse(passive(v)[0])
        self.assertEqual(len(passive(v)[0]),4)
        self.assertFalse(v.active_pairs());self.assertEqual(analyse(c['initial'],c['trace'])['ann_to_mixed'],[(0,1)])
    def test_periodic_budget(self):
        rs=[r['stats'] for r in read('g124_routes.json')['rows'] if r['group']=='periodic'];self.assertEqual(len(rs),155);self.assertEqual(sum(r['mixed_source_sccs']>r['gamma-delta']//2 for r in rs),34);self.assertEqual(sum(r['mixed_source_sccs']>r.get('directed_ann_outputs',0) for r in rs),154)
        for r in rs:
            self.assertEqual(r['ann_directed_loss'],3*r['gamma-delta']);self.assertLessEqual(2*r.get('directed_ann_outputs',0),r['gamma-delta']);self.assertEqual(r['gain'],2*r['gamma-delta']);self.assertEqual(r['uncompensated_mixed_phases'],r['gamma-delta'])
    def test_closure_reproduction(self):self.assertEqual(plain(closure_experiment()),read('g124_closure.json'))
    def test_closure_scope(self):
        z=read('g124_closure.json');s=z['stats'];self.assertEqual(s['complete_window']+s['node_limited'],s['roots']);self.assertEqual(s['edges']+s['excluded']+s['node_cut'],s['options']);self.assertEqual(s['mixed_hits'] if 'mixed_hits' in s else 0,0);self.assertGreater(s['product_states'],0)
        for r in z['rows']:
            if r['result']['stats'].get('directed_starts'):self.assertEqual(r['result']['status'],'complete_window')
    def test_complete_small_finite_window(self):
        u=read('g124_routes.json')['examples']['clean']['initial'];z=closure(u,10,144);self.assertEqual(z['status'],'complete_window');self.assertEqual(z['stats']['cyclic_sccs'],0)
if __name__=='__main__':unittest.main()
