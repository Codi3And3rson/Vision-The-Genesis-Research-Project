import unittest,json,hashlib,itertools,random
from pathlib import Path
from genesis_kernel import Universe
from g064_recurrence import native_step,canon,verify_mapping
from g095_cycle_growth import directed_cycle,round_step
from g095_homeostasis import transport,audit
from g095_register import experiment as register_experiment
from g095_search import generate,screen
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit
ROOT=Path(__file__).resolve().parent
def data(p):return json.loads((ROOT/p).read_text())
def norm(x):return json.loads(json.dumps(x))
class G095(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_directed_cycle_all_orientations(self):
        rng=random.Random(95095)
        for k in (1,2,3,4,8):
            cases=list(itertools.product(((1,1),(1,2),(2,1),(2,2)),repeat=k)) if k<=3 else [tuple((rng.randint(1,2),rng.randint(1,2)) for _ in range(k)) for _ in range(16)]
            for case in cases:
                u=Universe(capacity=128,fuel=128)
                for _ in range(k):u.new_agent('gamma');u.new_agent('delta')
                for i,(a,b) in enumerate(case):u.connect((2*i+1,0),(2*i+2,0));u.connect((2*i+1,a),(2*((i+1)%k)+2,b))
                c=directed_cycle(u);self.assertEqual(len(c),k)
                for _ in range(3):c,_=round_step(u,c)
                self.assertEqual(len(u.agents),8*k)
    def test_growth_replay(self):
        for r in data('g095_cycle_growth.json'):
            u=Universe.from_state(r['initial'])
            for e in r['prefix']:self.assertEqual(native_step(u,e['pair']),e)
            if r['status']=='cycle_growth_proof':
                c=directed_cycle(u);self.assertEqual(norm(c),r['cycle']);p=len(u.agents);log=[]
                for _ in range(r['rounds']):c,t=round_step(u,c);log+=t
                self.assertEqual(log,r['growth_trace']);self.assertEqual(len(u.agents),p+2*r['rounds']*r['cycle_length'])
            else:self.assertIsNone(directed_cycle(u))
            self.assertEqual(u.state(),r['terminal'])
    def test_screen_replay(self):
        for n,attempts in ((4,1600),(6,2200),(8,500)):
            d=data(f'g095_search_{n}.json');self.assertEqual(sum(1 for _ in generate(n,attempts,9500+n)),d['counts']['unique'])
            for i,r in enumerate(d['witnesses']):
                u=Universe.from_state(r['entry']);key=canon(u)
                for p in r['pairs']:u.rewrite(*p)
                self.assertEqual(u.state(),r['terminal']);self.assertEqual(canon(u),key)
                a=r['audit'];u=Universe.from_state(r['entry']);u.capacity=26;u.fuel=1000000
                for e in a['witness']['trace']:self.assertEqual(native_step(u,e['pair']),e)
                self.assertEqual(u.state(),a['witness']['terminal']);self.assertGreater(len(u.agents),24)
                if i%12==0:self.assertEqual(norm(audit(r['entry'],24,800)),a)
    def test_register_transport(self):self.assertEqual(norm(transport(data('g094_general.json')['cycle_entries'])),data('g095_transport.json'))
    def test_register_graph(self):self.assertEqual(norm(register_experiment()),data('g095_register.json'))
    def test_g093(self):
        for n in (1,4,16):self.assertEqual(variable_audit([1]*n)['orders'],5**n)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
