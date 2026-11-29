import unittest,hashlib
from pathlib import Path
from g098_barriers import *
from g098_validation import validate
from g098_refine import refine_last
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

class G098(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(STATS,{'records':1929,'mixed_only':1747,'gamma_preserving':1928,'delta_preserving':1747,'neither':1,'distinct':151})
        self.assertEqual(RECORDS,load('g098_inherited.json')['records'])
    def test_all_phases(self):
        expected=load('g098_validation.json');self.assertEqual(validate(),expected)
    def test_stratified_regeneration(self):
        rng=random.Random(98098);n=0
        for size in (6,8,10):
            rows=load(f'g098_barrier_{size}.json')['rows']
            for s in sorted({r['status'] for r in rows}):
                group=[r for r in rows if r['status']==s]
                for r in rng.sample(group,min(8,len(group))):
                    a=alternate(r['initial'],cap=48,steps=72,phases=10,color=other(r['meta']['color']))
                    self.assertEqual(json.loads(json.dumps(a)),{k:v for k,v in r.items() if k not in ('initial','meta')});n+=1
        self.assertEqual(n,77)
    def test_final_refinement(self):
        expected=load('g098_last.json');a=refine_last();self.assertEqual(json.loads(json.dumps(a)),expected)
    def test_population_potential(self):
        # Build each of the six rules at a bare active pair and independently check deltas.
        for x,y in itertools.combinations_with_replacement(('gamma','delta','epsilon'),2):
            u=Universe(capacity=10,fuel=10);u.new_agent(x);u.new_agent(y);u.connect((1,0),(2,0))
            for color in ('gamma','delta'):
                if not allowed(u,(1,2),color):continue
                a=Universe.from_state(u.state());a.rewrite(1,2);mixed=int({x,y}=={'gamma','delta'})
                self.assertEqual(count(a,color)-count(u,color),mixed)
                self.assertLessEqual(3*(count(a,other(color))-count(u,other(color)))+count(a,'epsilon')-count(u,'epsilon'),3*mixed-2*(1-mixed))
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
