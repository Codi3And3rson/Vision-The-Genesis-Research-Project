import unittest,json,hashlib
from pathlib import Path
from fractions import Fraction
from g113_algebra import *
from g113_cooperate import families,trap,closure,options
from g113_rank import vector
from g112_validate import minimal_trap,mixed_ann_trap
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def plain(x):return json.loads(json.dumps(x))
class G113(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_algebra_survey(self):self.assertEqual(plain(survey()),read('g113_algebra.json'))
    def test_families(self):self.assertEqual(plain(families()),read('g113_families.json'))
    def test_large_families(self):
        for h in (False,True):
            u,ps=trap(32,h);v,b=predict(u,ps);self.assertEqual(sum(len(x['basin']) for x in obstruction(v)),1);native(u,ps[::-1],v,b)
            for p in ps:
                sub=tuple(q for q in ps if q!=p);z,g=predict(u,sub);self.assertFalse(obstruction(z));native(u,sub,z,g)
    def test_minimal_examples(self):
        for r in read('g113_algebra.json')['examples'].values():
            u=clone(r['initial']);ps=tuple(map(tuple,r['batch']));v,b=predict(u,ps);self.assertEqual(v.state(),r['terminal']);self.assertEqual(obstruction(v),r['obstructions'])
            for p in ps:
                z,_=predict(u,tuple(q for q in ps if q!=p));self.assertFalse(obstruction(z))
    def test_native_classification(self):
        c=Counter()
        for r in read('g113_cooperative.json')['rows']:
            u=clone(r['initial']);v=clone(u);cl=r['classification'];weight=0;peak=len(v.agents)
            for p,w,rule in cl['trace']:
                self.assertEqual(v.rewrite(*p),rule);weight+=w;self.assertEqual(len(passive(v)[0]),weight);peak=max(peak,len(v.agents));c['steps']+=1
            z,_,_=core_forest(v);self.assertEqual(canon(z),canon(clone(cl['terminal'])));self.assertEqual(peak,cl['peak'])
            if cl['status']=='terminal':self.assertFalse(v.active_pairs())
            else:
                self.assertEqual(cl['status'],'flow_growth');cy=mixed_cycle(v);self.assertTrue(cy)
                for _ in range(8):cy,p=cycle_step(v,cy);c['extensions']+=1
            c[cl['status']]+=1
        self.assertEqual(c['terminal'],52);self.assertEqual(c['flow_growth'],20);print('independent classification replay:',dict(c),flush=True)
    def test_cooperative_closures(self):
        rows=read('g113_cooperative.json')['rows'];c=Counter()
        for r in rows:
            self.assertEqual(plain(closure(clone(r['initial']))),r['closure']);c[r['closure']['status']]+=1
        self.assertEqual(c,{'acyclic':53,'node_budget':19})
    def test_successive(self):
        r=read('g113_cooperative.json')['examples']['successive'];u=clone(r['initial']);
        for batch,key in zip(r['batches'],('intermediate','terminal')):
            ps=tuple(map(tuple,batch));v,b=predict(u,ps);self.assertEqual(v.state(),r[key]);self.assertFalse(obstruction(v));native(u,ps[::-1],v,b);u=v
    def test_rank(self):
        from g112_macro import admissible,free
        r=read('g113_rank.json');self.assertEqual(r['status'],'exact_obstruction');s=Counter();total=Fraction(0)
        for e in r['witnesses']:
            u=clone(e['initial']);v=clone(u);v.rewrite(*e['pair']);self.assertFalse(passive(v)[0]);self.assertTrue(admissible(u) and admissible(v));self.assertEqual(free(u),free(v));self.assertEqual(canon(v),canon(clone(e['terminal'])));a,b=vector(u),vector(v);d={k:b[k]-a[k] for k in a.keys()|b.keys() if b[k]!=a[k]};self.assertEqual(d,e['changes']);w=Fraction(e['weight']);self.assertGreater(w,0);total+=w
            for k,x in d.items():s[k]+=w*x
        self.assertEqual(total,1);self.assertTrue(all(x==0 for x in s.values()))
    def test_g112_traps(self):self.assertEqual(minimal_trap()['passive'],[5]);self.assertEqual(len(mixed_ann_trap()['passive']),2)
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
