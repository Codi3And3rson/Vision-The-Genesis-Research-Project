import json,unittest
from pathlib import Path
from g147_cover import setup,gauge,sweep,xor_map,basis
from g147_recur import orbits
from g147_strands import columns
from g147_demo import certify,attain
from g134_demo import reference
class G147(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=json.loads(Path('g136_cores.json').read_text())['rows'];cls.a=json.loads(Path('g147_cover.json').read_text())['rows'];cls.r=json.loads(Path('g147_recur.json').read_text())['rows'];cls.v=json.loads(Path('g147_verify.json').read_text())
    def test_transport(self):
        for a,c in zip(self.a,self.c):self.assertEqual(columns(c['core'])[0],a['columns'])
    def test_stable_rank(self):
        for a in self.a:
            b=a['stable_basis'];self.assertEqual(len(basis(b)),len(b));self.assertEqual(len(basis(xor_map(a['columns'],x) for x in b)),len(b));self.assertEqual(len(b),a['ranks'][-1])
    def test_orbits(self):
        self.assertEqual(sum(len(o)-1 if o==[0] else len(o) for a in self.a for o in orbits(a)),1083)
        self.assertEqual(sum(len(orbits(a))-1 for a in self.a),515)
    def test_sweep(self):
        for a,c in zip(self.a,self.c):
            b,tr,m=setup(c['core']);x=a['stable_basis'][0];self.assertEqual(gauge(b,sweep(b,tr,m,x)[0])[0],xor_map(a['columns'],x))
    def test_bounds(self):
        for r in self.r:
            c=next(c for c in self.c if c['id']==r['id']);self.assertEqual(r['minimum'],2*c['minimum']);self.assertEqual(r['maximum'],2*c['maximum']);self.assertEqual(r['gain'],0);self.assertEqual(r['scc'],1);self.assertEqual(r['initial']+certify(r,'max'),r['maximum']);self.assertEqual(r['initial']-certify(r,'min'),r['minimum'])
    def test_native_attainment(self):
        for r in self.r:
            e,_=reference(dict(witness=r['witness'],initial_population=r['initial']),max(2,max(r['max_cert']['counts'])+1,max(r['min_cert']['counts'])+1));self.assertEqual(attain(r,'max',e),r['maximum']);self.assertEqual(attain(r,'min',e),r['minimum'])
    def test_exhaustive_sweeps(self):
        self.assertEqual(sum(r['native_sweeps'] for r in self.v['stable']),1088);self.assertEqual(sum(r['nonzero'] for r in self.v['stable']),1083)
    def test_async(self):
        self.assertEqual(len(self.v['asynchronous']),12);self.assertEqual(sum(r['random_steps'] for r in self.v['asynchronous']),12288);self.assertTrue(all(r['initial_agents_all_consumed_at']<=1024 for r in self.v['asynchronous']))
