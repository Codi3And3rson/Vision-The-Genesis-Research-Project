import unittest,hashlib,subprocess,tempfile,json
from pathlib import Path
from g127_search import *
from g127_cover import experiment as cover_experiment,compressed
from g127_phase_check import audit
from g127_integer import experiment as integer_experiment
from g127_couple import experiment as couple_experiment
from g127_relaxed import query_relaxed

def plain(x):return json.loads(json.dumps(x))
class G127(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.bin=str(Path(cls.tmp.name)/'phase');cls.candidates=str(Path(cls.tmp.name)/'candidates.txt');subprocess.run(['g++','-O3','g127_phase.cpp','-o',cls.bin],check=True);cls.cpp=subprocess.check_output([cls.bin,cls.candidates],text=True)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_inherited_integrity(self):
        for p,h in read('G126_FILE_MANIFEST.json')['files'].items():self.assertEqual(hashlib.sha256(Path(p).read_bytes()).hexdigest(),h,p)
    def test_cpp(self):self.assertEqual(self.cpp,Path('g127_phase.txt').read_text());self.assertEqual(len(Path(self.candidates).read_text().splitlines()),49680)
    def test_numpy(self):
        z=audit();self.assertEqual(z,read('g127_phase_check.json'));self.assertEqual([list(map(int,l.split())) for l in self.cpp.splitlines()[1:]],[z[k] for k in ('match','reach','full','timing')]);self.assertEqual(z['eligible'],564720)
    def test_integer(self):self.assertEqual(plain(integer_experiment(self.candidates)),read('g127_integer.json'))
    def test_cover(self):self.assertEqual(plain(cover_experiment()),read('g127_cover.json'))
    def test_catalogue(self):
        rows,controls,hist=make_specs(self.candidates);rs=[r for f in ('g127_search.json','g127_remaining.json') for r in read(f)['rows']];key=lambda r:json.dumps(r['spec'],sort_keys=True);self.assertEqual(len(rs),1044);self.assertEqual(len(set(map(key,rs))),1044);self.assertEqual(set(map(key,rows)),set(map(key,rs)));self.assertEqual(sum(not r['cover']['uncovered'] for r in rs),600);self.assertTrue(all(r['status']=='unsat' and r['cover']==plain(cover(r['spec'])) for r in rs));self.assertEqual(plain(hist),read('g127_search.json')['generation']);self.assertEqual(len(controls),12)
    def test_relaxation(self):
        rs=[r for f in ('g127_search.json','g127_remaining.json') for r in read(f)['rows'] if not r['cover']['uncovered']];rr=read('g127_relaxed.json')['rows'];self.assertEqual(len(rr),600);self.assertEqual([r['spec'] for r in rs],[r['spec'] for r in rr]);self.assertTrue(all(r['status']=='unsat' for r in rr))
    def test_solver_sample(self):
        for f in ('g127_search.json','g127_remaining.json'):
            for r in read(f)['rows'][::max(1,len(read(f)['rows'])//5)]:self.assertEqual(query(r)['status'],'unsat')
        for r in read('g127_relaxed.json')['rows'][::149]:self.assertEqual(query_relaxed(r)['status'],'unsat')
    def test_pinned_controls(self):
        _,cs,_=make_specs(self.candidates)
        for c in cs:
            u=clone(c['initial']);st,ev,m=build(c['spec']);s,names=encode(st,ev,m,False,pin=u);self.assertEqual(Solver().run(s+'\n'+saturation(st,ev),names,timeout=5000)[0],'sat');self.assertEqual(analyse(c['initial'],c['trace'],c['mapping'])['stats']['directed_ann_outputs'],2)
    def test_native_coupling(self):self.assertEqual(plain(couple_experiment()),read('g127_couple.json'))
    def test_single_entry_regression(self):
        c=read('g126_witness.json')['rows'][0]['certificate']['witness'];t=fixed_transducer(clone(c['initial']),c['trace'],{int(a):b for a,b in c['mapping'].items()});g=phase_graph(t);p={i for i,w in enumerate(t['weights']) if w>0};z=compressed(g,p,set(g)-p);self.assertEqual(z['gain'],6);self.assertEqual(z['entries'],[3]);self.assertEqual(z['ancestors'][3],[4,7]);self.assertEqual(z['descendants'][3],[3])
if __name__=='__main__':unittest.main()
