import unittest,json,hashlib,random
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,ARITY
from g064_recurrence import canon,native_step,verify_mapping
from g095_cycle_growth import directed_cycle,round_step
from g096_pumping import replay,embedding,induced,experiment as pump_experiment
from g096_experiment import run,retry
from g096_small_pumps import experiment as small_experiment
from g096_closure import audit
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def data(name):return json.loads(Path(name).read_text())
def norm(x):return json.loads(json.dumps(x))
class G096(unittest.TestCase):
    def test_kernel(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_small_exhaustion(self):
        for n in (2,3,4):self.assertEqual(norm(run(n)),data(f'g096_search_{n}.json'))
    def test_inherited_pumping(self):
        d=data('g096_pumping.json');self.assertEqual(norm(pump_experiment()),d)
        for r in d['rows']:
            u=Universe.from_state(r['initial']);a=Universe.from_state(r['patch'])
            for e in r['prefix']:self.assertEqual(native_step(u,e['pair']),e)
            self.assertTrue(verify_mapping(a,induced(u,set(a.agents)),{x:x for x in a.agents}))
            self.assertEqual(norm(replay(u,r['patch'],r['pairs'],16)),r['replay'])
        self.assertEqual(len(d['rows']),69)
    def test_small_pumping(self):
        a,b=small_experiment();self.assertEqual(norm(a),data('g096_small_pumps.json'));self.assertEqual(norm(b),data('g096_small_refined.json'))
        rows=[r for r in a['rows'] if r['status']=='pump']+b['rows'];self.assertEqual(len(rows),1808)
        for r in rows:
            u=Universe.from_state(r['initial'])
            for e in r['prefix']:self.assertEqual(native_step(u,e['pair']),e)
            self.assertEqual(replay(u,r['patch'],r['pairs'],2)['increment'],r['increment'])
    def test_context_embedding(self):
        # Test every distinct inherited patch in three arbitrary larger contexts.
        rng=random.Random(96096);seen=set();num=0
        for r in data('g096_pumping.json')['rows']:
            a=Universe.from_state(r['patch']);k=canon(a)
            if k in seen:continue
            seen.add(k)
            for mode in range(3):
                u=Universe.from_state(a.state());u.capacity=256;u.fuel=1000
                # Fresh independent outside agents with some or all boundary ports attached.
                free=[(x,p) for x in a.agents for p in range(ARITY[a.agents[x]]+1) if (x,p) not in a.wires]
                for i,p in enumerate(free):
                    if mode==0 and i%2:continue
                    knd='epsilon' if mode==1 else rng.choice(['gamma','delta']);b=u.new_agent(knd);u.connect(p,(b,0))
                self.assertEqual(replay(u,a.state(),r['pairs'],8)['increment'],r['increment']);num+=1
        self.assertEqual(num,93)
    def test_witnesses_and_retry(self):
        # Audit first 6 of each outcome with fresh cache, replay native traces.
        rows=[r for n in (2,3,4) for r in data(f'g096_search_{n}.json')['rows']]
        cnt=Counter()
        for r in rows:
            if cnt[r['status']]>=6:continue
            a=audit(r['initial'],trace=True);self.assertIn(a['status'],('quiescent','growth','overflow'));cnt[r['status']]+=1
            u=Universe.from_state(r['initial']);u.capacity=26;u.fuel=1000000
            for e in a['trace']:self.assertEqual(native_step(u,e['pair']),e)
            self.assertEqual(u.state(),a['terminal'])
        rng=random.Random(96096);sample=rng.sample([r for r in rows if r['status']=='overflow'],96)
        self.assertEqual(norm(retry(sample,36,400)),data('g096_retry.json'))
        # All old proof records: recheck one complete cycle round at certified state.
        for r in data('g095_cycle_growth.json'):
            if r['status']!='cycle_growth_proof':continue
            u=Universe.from_state(r['initial'])
            for e in r['prefix']:self.assertEqual(native_step(u,e['pair']),e)
            c=directed_cycle(u);self.assertEqual(norm(c),r['cycle']);n=len(u.agents);round_step(u,c);self.assertEqual(len(u.agents),n+2*len(c))
    def test_g093(self):self.assertEqual(variable_audit([1]*4)['orders'],5**4)
    def test_g086_4(self):self.assertEqual(service_audit(4,trace=False)['counts'],{'strict':33440**4})
    def test_g086_16(self):self.assertEqual(service_audit(16,trace=False)['counts'],{'strict':33440**16})
if __name__=='__main__':unittest.main()
