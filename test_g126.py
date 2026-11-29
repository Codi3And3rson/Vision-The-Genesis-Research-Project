import unittest,hashlib,json,subprocess,tempfile
from pathlib import Path
from g126_witness import *
from g126_finite import experiment as finite_experiment
from g126_propagation import experiment as propagation_experiment
from g126_phase_check import check

def plain(x):return json.loads(json.dumps(x))
class G126(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_local(self):self.assertEqual(plain(local()),read('g126_local.json'))
    def test_controls(self):self.assertEqual(plain(controls()),read('g126_controls.json'))
    def test_finite(self):self.assertEqual(plain(finite_experiment()),read('g126_finite.json'))
    def test_catalogue(self):self.assertEqual(plain(catalogue()),read('g126_catalogue.json'))
    def test_propagation(self):self.assertEqual(plain(propagation_experiment()),read('g126_propagation.json'))
    def test_phase_exact(self):self.assertEqual(plain([check(m) for m in (2,4)]),read('g126_phase_check.json'))
    def test_phase_independent(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'phase');subprocess.run(['g++','-O3','g126_phase.cpp','-o',p],check=True);self.assertEqual(subprocess.check_output([p],text=True),Path('g126_phase.txt').read_text())
    def test_coverage(self):
        rs=[r for f in ('g126_target.json','g126_full.json') for r in read(f)['rows']];keys=lambda rs:{json.dumps(r['spec'],sort_keys=True) for r in rs};self.assertEqual(len(rs),1295);self.assertEqual(len(keys(rs)),len(rs));self.assertEqual(keys(rs),keys(targeted_specs()['rows']));self.assertEqual(Counter(r['budget'] for r in rs),{'unsat':1294,'sat':1});self.assertTrue(all(r['compensated'] in ('unsat','implied_unsat') for r in rs))
        self.assertEqual(len(read('g126_search.json')['rows']),141);self.assertTrue(all(r['budget']=='unsat' for r in read('g126_search.json')['rows']));self.assertEqual(len(read('g126_combine.json')['rows']),95);self.assertTrue(all(r['connected_budget']=='unsat' for r in read('g126_combine.json')['rows']))
    def test_solver_sample(self):
        for r in read('g126_search.json')['rows'][::19]:self.assertEqual(query({k:r[k] for k in ('group','spec')})['budget'],'unsat')
        for r in read('g126_combine.json')['rows'][::12]:
            z=query2({k:r[k] for k in ('group','spec','control')});self.assertEqual(z['connected_budget'],'unsat')
            if r['control']:self.assertEqual(z['pinned'],'sat');self.assertEqual(z['pinned_wrong_budget'],'unsat')
        for r in read('g126_full.json')['rows'][::137]:self.assertEqual(target_query({k:r[k] for k in ('group','source','spec','handshake')})['budget'],r['budget'])
    def test_witness(self):self.assertEqual(plain(experiment()),read('g126_witness.json'))
    def test_return(self):
        r=read('g126_witness.json')['rows'][0]['certificate'];self.assertEqual(r['gateway'],dict(target=3,ancestors=[4,7],descendants=[3],gain=6));self.assertEqual(r['native_replay']['peak'],14);self.assertEqual(r['pump']['population'][-1],394);self.assertEqual(r['directed_returns'],[[7,3]])
if __name__=='__main__':unittest.main()
