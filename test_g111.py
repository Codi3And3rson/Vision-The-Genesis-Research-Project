import unittest,hashlib,json
from pathlib import Path
from g111_forest import *
from g111_validate import replay
from g111_cycles import run as cycle_run
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit
from fractions import Fraction

def plain(x):return json.loads(json.dumps(x))
class G111(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_independent_small(self):
        for n in (2,3):
            seen=set();ports=[(a,p) for a in range(1,n+1) for p in range(3)]
            for kinds in product(('gamma','delta'),repeat=n):
                for edges in matchings(ports,True):
                    u=Universe(capacity=64,fuel=64)
                    for k in kinds:u.new_agent(k)
                    for a,b in edges:u.connect(a,b)
                    if not passive(u)[0]:seen.add(canon(u))
            self.assertEqual(seen,{canon(u) for u in forest_exact(n)})
    def test_generator(self):
        for n in (2,3):self.assertEqual(plain(run(n,'partial')),read(f'g111_forest_{n}_partial.json'))
    def test_rank(self):
        r=read('g111_ranking.json');weights=[];total=Counter()
        for e in r['witnesses']:
            u=clone(e['initial']);v,w,rule=observe(u,tuple(e['pair']));self.assertEqual(w,0);self.assertEqual(rule,e['rule']);self.assertEqual(canon(v),canon(clone(e['terminal'])))
            self.assertFalse(mixed_cycle(u));self.assertFalse(mixed_cycle(v));self.assertTrue(all(defect(u)[0]) and all(defect(v)[0]))
            a,b=features(u),features(v);diff={k:b[k]-a[k] for k in a.keys()|b.keys() if b[k]!=a[k]};self.assertEqual(diff,e['changes']);weight=Fraction(e['weight']);self.assertGreater(weight,0);weights.append(weight)
            for k,d in diff.items():total[k]+=weight*d
        self.assertEqual(sum(weights),1);self.assertTrue(all(v==0 for v in total.values()))
    def test_cycles(self):self.assertEqual(plain(cycle_run()),read('g111_cycles.json'))
    def test_replay(self):self.assertEqual(replay(),read('g111_replay.json'))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
