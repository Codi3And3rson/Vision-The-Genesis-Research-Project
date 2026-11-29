import json,unittest,random
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g064_recurrence import canon,verify_mapping,mapping,four_step,screen,scaffold_audit
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'g064_results.json').read_text())

class TestG064(unittest.TestCase):
    def test_screen_reproduction(self):
        summary,w=screen();self.assertEqual(summary,D['screen']);self.assertEqual(len(w),2)
        for a,b in zip(w,D['witnesses']):
            for k in ('initial','pairs','terminal','mapping'):
                self.assertEqual(json.loads(json.dumps(a[k])),b[k])
    def test_isomorphism_relabel_and_ports(self):
        for w in D['witnesses']:
            a=Universe.from_state(w['initial']);b=Universe.from_state(w['terminal']);m={int(k):v for k,v in w['mapping'].items()}
            self.assertTrue(verify_mapping(a,b,m));self.assertFalse(set(a.agents)&set(b.agents))
            for seed in range(32):
                ids=list(range(10,10+len(a.agents)));random.Random(seed).shuffle(ids);mm=dict(zip(a.agents,ids));v=Universe(capacity=32,fuel=32,agents={mm[x]:s for x,s in a.agents.items()},next_id=20)
                for x,y in a.wires.items():
                    if x<y:v.connect((mm[x[0]],x[1]),(mm[y[0]],y[1]))
                self.assertEqual(canon(a),canon(v));self.assertTrue(verify_mapping(a,v,mm))
            x,y=next(iter(b.wires.items()));del b.wires[x];del b.wires[y];self.assertIsNone(mapping(a,b))
    def test_all_four_step_paths_and_cuts(self):
        for w in D['witnesses']:
            r=four_step(w['initial']);self.assertEqual(json.loads(json.dumps(r)),w['four_step_audit']);self.assertEqual(r['counts'],{'restored':5,'not_restored_8_agents':20,'not_restored_12_agents':10})
            for i,cut in enumerate(w['wire_deletions']):
                self.assertEqual(json.loads(json.dumps(four_step(w['initial'],i))),cut);self.assertNotIn('restored',cut['counts'])
    def test_long_run_independent_replay(self):
        for w in D['witnesses']:
            r=w['long_run'];u=Universe.from_state(r['initial']);births=consumed=0;peak=len(u.agents);rules=Counter()
            for cycle in r['records']:
                old=Universe.from_state(u.state())
                for ev in cycle['trace']:
                    before=set(u.agents);self.assertEqual(digest(u.state()),ev['before']);self.assertEqual(tuple(ev['pair']),u.active_pairs()[0]);rule=u.rewrite(*ev['pair']);self.assertEqual(rule,ev['rule']);self.assertEqual(digest(u.state()),ev['after'])
                    self.assertEqual(sorted(set(u.agents)-before),ev['born']);self.assertEqual(sorted(before-set(u.agents)),ev['consumed']);births+=len(ev['born']);consumed+=len(ev['consumed']);rules[rule]+=1;peak=max(peak,len(u.agents))
                self.assertTrue(verify_mapping(old,u,{int(k):v for k,v in cycle['mapping'].items()}));self.assertFalse(set(old.agents)&set(u.agents))
            self.assertEqual(u.state(),r['terminal']);self.assertEqual((births,consumed,peak,dict(rules)),(r['births'],r['consumed'],r['peak_agents'],r['rules']));self.assertEqual(u.fuel,0)
    def test_scaffold_audit(self):
        x=scaffold_audit();self.assertEqual(json.loads(json.dumps(x)),D['scaffold']);self.assertFalse(x['graph_isomorphic']);self.assertEqual(x['initial_agents']+x['births']-x['consumed'],x['terminal_agents']);self.assertEqual(x['terminal_cleaner_auxiliaries'],[[None,None],[None,None]]);self.assertEqual(x['native_born_survivors'],1)
if __name__=='__main__':unittest.main()
