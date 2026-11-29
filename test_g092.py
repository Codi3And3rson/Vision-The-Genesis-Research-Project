import unittest,json,hashlib
from pathlib import Path
from g092_demand import *
from g092_experiment import experiment,literal_job
from g064_recurrence import rooted
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'g092_results.json').read_text())
def norm(x):return json.loads(json.dumps(x))
class G092(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_complete_experiment(self):
        self.assertEqual(norm(experiment()),DATA)
    def test_internal_wiring_only(self):
        for n in (1,3,8):
            t=r.R(r.D(r.H(r.D()),r.F));u,m=job_world(t,n,n,False);v,z=job_world(t,n,n,True)
            self.assertEqual(m,z);self.assertEqual(u.agents,v.agents);self.assertEqual(len(rooted(u,1)[1]),len(u.agents));self.assertEqual(len(rooted(v,1)[1]),len(v.agents))
            self.assertEqual({x for x in edges(u)^edges(v) if all(p[0]!=m['B'] for p in x)},set())
            self.assertEqual(u.active_pairs(),[]);self.assertEqual(v.active_pairs(),[tuple(sorted((m['B'],m['K'][0])))])
    def test_literal_jobs(self):
        for a in DATA['literal']:
            b=literal_job(a['tree'],a['reserve'],a['jobs']);self.assertEqual(b,{k:a[k] for k in ('orders','rejected','visits')})
    def test_trace_replay(self):
        for a in DATA['selectors']+DATA['jobs']+DATA['scaling']:
            if 'trace' not in a:continue
            u=Universe.from_state(a['initial'])
            for e in a['trace']:self.assertEqual(native_step(u,e['pair']),e)
            self.assertEqual(u.state(),a['terminal']);self.assertEqual(a['initial_agents']+a['births']-a['consumed'],a['final_agents'])
    def test_bypass_and_scaling(self):
        self.assertTrue(all(a['unsafe'] and not a['orders'] and not a['bounded'] for a in DATA['controls']))
        for a in DATA['scaling']:
            n=a['jobs'];self.assertEqual(a['orders'],2**(2*n+2) if a['busy'] else 1)
            if a['busy']:self.assertEqual(a['release_tick'],6*n+1);self.assertEqual(a['states'],8*n+10)
if __name__=='__main__':unittest.main()
