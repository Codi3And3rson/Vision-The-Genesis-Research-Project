import unittest,json,hashlib
from pathlib import Path
from g135_certify import edges,extremum,instantiate
from g135_identity import distances
from g064_recurrence import canon
from genesis_kernel import Universe

def read(n):return json.loads(Path(n).read_text())
class G135(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed=read('g134_seed.json');cls.old=read('g134_realize.json')['rows'];cls.ext=read('g135_extrema.json')['rows'];cls.injury=read('g135_injury.json');cls.identity=read('g135_identity.json');cls.rewire=read('g135_rewire.json');cls.mut=read('g135_mutant_verify.json')['rows'];cls.opt=read('g135_optimize.json')
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_independent_edges(self):
        for r in self.old:self.assertEqual(edges(r['spec']),{(a,b):d for a,b,d in r['phase_edges']})
    def test_independent_bounds(self):
        for r,z in zip(self.old,self.ext):
            e=edges(r['spec']);w=[2 if k=='M' else -2 for k in r['spec']['order']];self.assertEqual(extremum(e,w),z['max_certificate']);self.assertEqual(extremum(e,[-x for x in w]),z['min_certificate']);self.assertEqual(r['initial']+r['bound']['extra'],z['maximum'])
    def test_native_extrema(self):
        for r,z in zip(self.old,self.ext):
            for k in ('min','max'):
                v,seq=instantiate(r['witness'],z[k+'_certificate']['counts']);self.assertEqual(len(v.agents),z['minimum' if k=='min' else 'maximum']);self.assertEqual(seq,z[k+'_sequence'])
    def test_distinct_minimal_states(self):
        self.assertEqual((self.ext[0]['minimum'],self.ext[0]['maximum'],self.ext[9]['minimum'],self.ext[9]['maximum']),(14,76,14,66));self.assertNotEqual(canon(Universe.from_state(self.ext[0]['min_state'])),canon(Universe.from_state(self.ext[9]['min_state'])))
    def test_reconvergence(self):self.assertEqual(self.identity['stats'],{'prefix_steps':14048,'completion_steps':2112,'exact_boundary_matches':96})
    def test_injury_catalogue(self):
        from collections import Counter
        self.assertEqual(Counter((r['kind'],len(r['items'])) for r in self.injury['rows']),{('wire',1):21,('wire',2):210,('agent',1):14,('agent',2):91});self.assertEqual(self.injury['stats']['terminal_replays'],1008)
    def test_injury_caps(self):
        D=distances(self.seed)
        for r in self.injury['rows']:
            k,j=r['blocked'];self.assertEqual(r['step_bound'],sum(k+D[j][0]+D[0][b] for b in range(16)));self.assertLessEqual(r['actual_steps'],r['step_bound']);self.assertLessEqual(r['peak'],76)
    def test_rewire_catalogue(self):self.assertEqual(len(self.rewire['rows']),420);self.assertEqual(self.rewire['stats']['creation_first_growth_certificate'],335);self.assertEqual(self.rewire['stats']['random_terminal'],81)
    def test_mutant_bounds(self):
        self.assertEqual([r['entry_maximum'] for r in self.mut],[80,60,74,80]);self.assertEqual([r['root_upper_bound'] for r in self.mut],[136,106,156,146]);self.assertTrue(all(r['root_random_peak']<=r['root_upper_bound'] for r in self.mut));self.assertTrue(all(r['entry_maximum']!=76 for r in self.mut))
    def test_phase_order_screen(self):self.assertEqual(len(self.opt['rows']),64);self.assertEqual(min(r['maximum'] for r in self.opt['rows']),66);self.assertEqual(sum(r['maximum']==66 for r in self.opt['rows']),13);self.assertEqual(len(self.opt['winners']),4)
    def test_new_native_optima(self):
        for r in self.opt['winners']:self.assertEqual((r['native_status'],r['minimum'],r['maximum']),('sat',14,66))
if __name__=='__main__':unittest.main()
