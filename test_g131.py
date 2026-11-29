import unittest
from g131_shapes import *
from g131_check import normalize
from g131_path_solver import query as nested
from g131_direct import query as explicit
from g131_lex import query as lex
from g130_verify_routes import compare

class TestG131(unittest.TestCase):
    def test_foundation(self):
        import hashlib
        self.assertEqual(hashlib.sha256(__import__('pathlib').Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_inherited(self):self.assertEqual(len(controls()),13)
    def test_local_class(self):
        r=read('g131_shapes.json');self.assertEqual(sum(r['stats']['depth_'+str(i)] for i in range(3)),8339);self.assertEqual(len(r['rows']),97)
    def test_parity(self):
        for r in read('g131_shapes.json')['rows']:
            z=r['result'];l=[v for _,v in z['lengths']];self.assertEqual(sum(l)+sum(z['cycles']),12);self.assertTrue(all(x%2==0 for x in l[:6]));self.assertTrue(all(x%2==1 for x in l[6:]));self.assertEqual(sum(x>0 for x in l[:6]),2)
    def test_relabel(self):
        for r in read('g131_shapes.json')['rows']:
            _,q=normalize(r);z=shape(q);self.assertEqual(z['gain'],r['result']['gain'])
    def test_open(self):
        r=read('g131_realize.json');self.assertEqual(r['stats']['native_sat'],12);self.assertEqual(r['stats']['queries'],54)
        for x in r['rows']:
            if 'witness' in x:self.assertEqual(period(x['witness'])['Q'],2)
    def test_closed(self):
        r=read('g131_closed.json');self.assertEqual(r['stats']['native_sat'],9);self.assertEqual(r['stats']['queries'],48)
        for x in r['rows']:
            if 'witness' in x:
                self.assertEqual(x['lineage']['covered'],sorted(i for i,k in enumerate(x['spec']['order']) if k!='M'));self.assertEqual(x['lineage']['gain'],6);self.assertTrue(x['ledger']['closed']);self.assertEqual(x['ledger']['X'],1)
    def test_native_causal(self):
        for f in ('g131_realize.json','g131_closed.json'):
            for r in read(f)['rows']:
                if 'witness' in r:
                    z=shape(r['spec']);self.assertEqual(set(map(tuple,z['edges'])),{(a,b) for a,b,k in r['certificate']['phase_edges']});self.assertGreater(compare(r['witness']),0)
    def test_solver_pins(self):
        for mode,p in read('g131_check.json')['pins'].items():
            for fn in (nested,explicit,lex):self.assertEqual(fn(mode,'none',4000,p)['status'],'sat')
    def test_phase_coverage(self):
        for r in read('g131_shapes.json')['rows']:
            q=r['spec'];g=nx.DiGraph();g.add_nodes_from(range(6));g.add_edges_from((q[s][j]//2,j) for s in ('g','d') for j in range(6));ts=r['result']['entries'];self.assertEqual(len(set().union(*(nx.descendants(g,t)|{t} for t in ts))),r['result']['covered_creation'])
    def test_evidence(self):
        s=read('g131_check.json')['stats'];self.assertEqual(s['witnesses'],21);self.assertEqual(s['new_vs_G130'],21);self.assertEqual(s['full_ancestry'],9);self.assertEqual(s['rewrites'],32256)
if __name__=='__main__':unittest.main(verbosity=2)
