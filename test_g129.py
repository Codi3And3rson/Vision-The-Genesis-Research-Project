import unittest,json,hashlib
from pathlib import Path
from g129_lineage import catalogue,analyse_defects,experiment as lineage_experiment,read,period,clone,sign
from g129_local import experiment as local_experiment
from g129_abstract import experiment as abstract_experiment
from g129_synthesis import generate,controls,query

def plain(x):return json.loads(json.dumps(x))
class G129(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_inherited_integrity(self):
        for p,h in read('G128_FILE_MANIFEST.json')['files'].items():self.assertEqual(hashlib.sha256(Path(p).read_bytes()).hexdigest(),h,p)
    def test_lineage(self):self.assertEqual(plain(lineage_experiment()),read('g129_lineage.json'))
    def test_local(self):self.assertEqual(plain(local_experiment()),read('g129_local.json'))
    def test_abstract(self):self.assertEqual(plain(abstract_experiment()),read('g129_abstract.json'))
    def test_native_record_scope(self):
        z=read('g129_synthesis.json');rs=generate();self.assertEqual(plain(rs),[{k:r[k] for k in ('group','spec','kind','cover')} for r in z['rows']]);self.assertEqual(len(rs),132);self.assertTrue(all(r['status']=='unsat' for r in z['rows']));self.assertEqual(len({json.dumps(r['spec'],sort_keys=True) for r in rs}),44)
    def test_solver_sample(self):
        rs=generate()
        for i in (0,1,2,63,64,65,129,130,131):self.assertEqual(query(rs[i])['status'],'unsat')
    def test_pinned(self):
        for c,ref in zip(controls(),read('g129_synthesis.json')['pinned']):
            q=query(c);self.assertEqual(q['status'],'sat');self.assertEqual(plain(q['ledger']),ref['ledger']);self.assertEqual(plain(q['lineage']),ref['lineage']);self.assertEqual(q['replay'],ref['replay'])
    def test_wrong_slack_class(self):
        cs=controls();self.assertEqual(query(cs[0]|{'kind':'delta'})['status'],'unsat');self.assertEqual(query(cs[0]|{'kind':'open'})['status'],'unsat');self.assertEqual(query(cs[-1]|{'kind':'gamma'})['status'],'unsat')
    def test_positive_return(self):
        z=analyse_defects(catalogue()[171]);self.assertEqual(z['covered'],[4,7]);self.assertEqual(z['stranded'],[1,6]);self.assertEqual(z['gain'],6);self.assertEqual(z['stats']['entries'],1);self.assertEqual(z['stats']['returns'],1)
    def test_two_return(self):
        z=analyse_defects(catalogue()[-1]);self.assertEqual(z['stats']['entries'],2);self.assertEqual(z['stats']['returns'],2);self.assertEqual(z['stats']['covered_ann'],4);self.assertEqual(z['stats']['stranded_ann'],4);self.assertEqual(z['gain'],12)
    def test_zero_excess(self):
        for r in read('g129_lineage.json')['rows']:
            if sum(x['X'] for x in r['groups'].values())==0:
                self.assertEqual(r['stats']['births'],r['stats']['ann']+r['stats']['returns']);self.assertTrue(all(x['sink'] in ('A','R') for x in r['birth_routes']))
if __name__=='__main__':unittest.main()
