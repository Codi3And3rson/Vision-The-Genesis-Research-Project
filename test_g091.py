import unittest,json,hashlib
from pathlib import Path
from g091_request import *
from g091_experiment import trees,chain,independent_count
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'g091_results.json').read_text())
def normalized(v):return json.loads(json.dumps(v))
class G091(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_all_small_and_independent_orders(self):
        rows=[]
        for n in range(1,5):
            for t in trees(n):
                if not model(t)[4]:continue
                a=audit(t);a['independent_orders']=independent_count(model(t)[0]);self.assertEqual(a['orders'],a['independent_orders']);rows.append(a)
        self.assertEqual(normalized(rows),DATA['small'])
    def test_prefix_and_bypass(self):
        for a,b in zip(DATA['retention_prefix'],DATA['controls']):
            t=a['tree'];r=audit(t,retain=True,trace='trace' in a);self.assertEqual(normalized(r),a);self.assertEqual(normalized(audit(t,control='bypass')),b);self.assertEqual(b['unsafe'],1)
    def test_literal_requests(self):
        for t in (R(D()),R(R(D())),R(D(H(R(D())),R(E))),D(R(D()),R(F))):
            a=audit(t,literal=True);self.assertEqual(a['orders'],independent_count(model(t)[0]));self.assertEqual(a['unsafe'],0)
        t=R(D());u,l,*_=setup(t);u,l,_=advance(u,l,u.active_pairs()[0],model(t)[1]);self.assertEqual(len(u.active_pairs()),2)
        for q in u.active_pairs():
            v,m,e=advance(u,l,q,model(t)[1]);self.assertEqual(len(v.active_pairs()),1);v,m,_=advance(v,m,v.active_pairs()[0],model(t)[1]);a,b=v.active_pairs()[0];g=a if v.agents[a]=='gamma' else b;self.assertEqual(v.wires[(g,1)],(g,2))
    def test_chains_and_samples(self):
        for row in DATA['chains']:
            n=row['requests'];self.assertEqual(row['orders'],2**(n+1));self.assertEqual(row['states'],4*n+5)
            if n in (1,2,4,8,16,128):self.assertEqual(normalized(audit(row['tree'],trace='trace' in row)),row)
        for row in DATA['large']:
            for a in row['runs']:
                self.assertEqual(a['initial_agents']+a['births']-a['consumed'],a['final_agents']);self.assertEqual(a['survivors'],1)
            if row['n']<=32:
                a=row['runs'][0];self.assertEqual(normalized(run(row['tree'],seed=a['seed'],mode=a['mode'],trace='trace' in a)),a)
    def test_trace_replay(self):
        rows=DATA['chains']+DATA['retention_prefix']+[a for x in DATA['large'] for a in x['runs']]
        for a in rows:
            if 'trace' in a:
                u=Universe.from_state(a['initial'])
                for e in a['trace']:self.assertEqual(native_step(u,e['pair']),e)
                self.assertEqual(u.state(),a['terminal']);self.assertEqual(a['initial_agents']+a['births']-a['consumed'],a['final_agents'])
if __name__=='__main__':unittest.main()
