import unittest,hashlib
from g121_extended import *
from g121_models import experiment as model_experiment
from g121_brute import native_enum

class G121(unittest.TestCase):
    def test_kernel(self):
        with open('genesis_kernel.py','rb') as f:self.assertEqual(hashlib.sha256(f.read()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_template_coverage(self):
        r=read('g121_slots.json');expected={(o,g,d) for o in [('M','M','G','D'),('M','M','D','G'),('M','G','M','D')] for g,d in product(assignments(o,'G'),assignments(o,'D'))};self.assertEqual(len(expected),432);self.assertEqual(expected,{(tuple(x['order']),tuple(x['g']),tuple(x['d'])) for x in r['rows']});self.assertEqual(len(r['rows']),432)
        for x in r['rows']:
            st,ev,m=template(tuple(x['order']),x['g'],x['d']);self.assertEqual([len(a) for a in st],x['population']);self.assertEqual(set(st[0]),set(m));self.assertEqual(set(st[-1]),set(m.values()));self.assertFalse(set(st[0])&set(st[-1]))
    def test_base_solver_sample(self):
        r=read('g121_slots.json')['rows'];s=Solver();ids={i for i,x in enumerate(r) if x['unrestricted']=='sat'}|set(range(0,len(r),17));
        for i in sorted(ids):
            x=r[i];st,ev,m=template(tuple(x['order']),x['g'],x['d']);z,model=s.run(*encode(st,ev,m,False));self.assertEqual(z,x['unrestricted']);self.assertEqual(s.run(*encode(st,ev,m,True))[0],'unsat')
            if model is not None:materialize(st,ev,m,model)
    def test_all_model_counts(self):
        z=model_experiment();expected=read('g121_models.json');self.assertEqual(z['stats'],expected['stats']);self.assertEqual([(r['index'],r['status'],r['assignments']) for r in z['rows']],[(r['index'],r['status'],r['assignments']) for r in expected['rows']])
    def test_delayed_coverage(self):
        z=read('g121_extended.json');base=read('g121_slots.json')['rows'];expected={(i,(s,k)) for i in range(len(base)) for s,k in product(('d','g'),range(4))};self.assertEqual(expected,{(r['base'],tuple(r['slot'])) for r in z['delayed']});self.assertEqual(len(z['delayed']),3456);self.assertTrue(all(r['cyclefree']=='unsat' for r in z['delayed']))
        s=Solver()
        for r in z['delayed'][::101]:
            x=base[r['base']];st,ev,m=template(tuple(x['order']),x['g'],x['d'],extra=(tuple(r['slot']),));self.assertEqual([len(a) for a in st],r['population']);self.assertLessEqual(len(set(st[0])&set(st[-1])),1);self.assertEqual(len(st[0]),x['population'][0]+1);self.assertEqual(s.run(*encode(st,ev,m,True))[0],'unsat')
    def test_native_periods(self):
        z=read('g121_extended.json');self.assertEqual(len(z['replays']),40)
        for r in z['replays']:
            cert=r['certificate'];self.assertEqual(repeat_fixed(cert),r['replay']);u=clone(cert['initial']);t=transducer(u,cert['trace']);self.assertEqual(exact(phase_graph(t),t['weights'])['gain'],4)
    def test_brute_controls(self):
        z=read('g121_brute.json');base=read('g121_slots.json')['rows'];self.assertEqual(z['stats']['templates'],33)
        for r in z['rows']:
            x=base[r['index']];st,ev,m=template(tuple(x['order']),x['g'],x['d']);self.assertEqual(json.loads(json.dumps(native_enum(st,ev,m))),{k:v for k,v in r.items() if k!='index'})
    def test_inherited_positive_controls(self):self.assertEqual(len(inherited_controls(Solver())),3)
if __name__=='__main__':unittest.main()
