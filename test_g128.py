import unittest,hashlib,json
from pathlib import Path
from g128_search import *
from g128_ledger import experiment as ledger_experiment,period
from g128_balance import experiment as balance_experiment,mandatory,partition_count
from g128_coupling import experiment as coupling_experiment

def plain(x):return json.loads(json.dumps(x))
def key(r):return json.dumps(r['spec'],sort_keys=True)
class G128(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_inherited_integrity(self):
        for p,h in read('G127_FILE_MANIFEST.json')['files'].items():self.assertEqual(hashlib.sha256(Path(p).read_bytes()).hexdigest(),h,p)
    def test_generation(self):
        c=read('g128_catalogue.json');r,controls,h,p,a=generate();self.assertEqual(plain(r),c['rows']);self.assertEqual(plain(h),c['generation']);self.assertEqual(p,c['phase']);self.assertEqual(a,c['abstract']);self.assertEqual(len(controls),8)
    def test_coverage_and_search(self):
        c=read('g128_catalogue.json');r=[r for f in ('g128_search.json','g128_full.json') for r in read(f)['rows']];self.assertEqual(len(r),564);self.assertEqual(len(set(map(key,r))),564);self.assertTrue(all(x['status']=='unsat' for x in r));self.assertEqual({key(x) for x in r if not x['cover']['uncovered']},{key(x) for x in c['rows'] if not x['cover']['uncovered']});self.assertEqual(len([x for x in r if not x['cover']['uncovered']]),516)
    def test_solver_sample(self):
        for f in ('g128_search.json','g128_full.json'):
            for r in read(f)['rows'][::max(1,len(read(f)['rows'])//5)]:self.assertEqual(query(r)['status'],'unsat')
    def test_pinned(self):
        for c in read('g128_catalogue.json')['pinned']:
            w=c['witness'];u=clone(w['initial']);st,ev,m=build(w['spec']);s,names=encode(st,ev,m,False,pin=u);self.assertEqual(Solver().run(s+'\n'+budget(st,ev,2),names,timeout=5000)[0],'sat');self.assertEqual(Solver().run(s+'\n'+budget(st,ev,1),names,timeout=5000)[0],'unsat');self.assertEqual(period(w)['sigma'],2)
    def test_ledger(self):self.assertEqual(plain(ledger_experiment()),read('g128_ledger.json'))
    def test_balance(self):self.assertEqual(plain(balance_experiment()),read('g128_balance.json'))
    def test_coupling(self):self.assertEqual(plain(coupling_experiment()),read('g128_coupling.json'))
    def test_g126_positive_return(self):
        c=read('g126_witness.json')['rows'][0]['certificate']['witness'];z=certify(c,8);self.assertEqual(z['cover']['entries'],[3]);self.assertEqual(z['cover']['gain'],6);self.assertEqual(period(c)['X'],1)
    def test_two_entry_regression(self):
        c=read('g127_couple.json')['control']['witness'];z=certify(c,8);self.assertEqual(len(z['cover']['entries']),2);self.assertEqual(z['cover']['gain'],12);self.assertEqual(period(c)['sigma'],4)
if __name__=='__main__':unittest.main()
