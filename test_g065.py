import json,unittest
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe,digest
from g064_recurrence import verify_mapping
from g065_open_recurrence import scan,random_open,return_audit,cut_initial,service_screen
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'g065_results.json').read_text());OLD=json.loads((ROOT/'g064_results.json').read_text())
def norm(x):return json.loads(json.dumps(x))
class G065Tests(unittest.TestCase):
    def test_open_screen_reproduction(self):
        self.assertEqual(norm(scan()),D['screen']);self.assertEqual(D['screen']['counts']['unique'],12338);self.assertFalse(D['screen']['candidates'])
    def test_larger_reproduction(self):
        for x in D['larger']:self.assertEqual(norm(random_open(x['n'])),x);self.assertFalse(x['candidates'])
    def test_closed_and_cut_audits(self):
        for v in D['closed']:
            a=v['audit'];self.assertEqual(norm(return_audit(a['initial'],a['depth'],a['max_agents'])),a)
            self.assertEqual(a['counts'],{'full_return':140,'depth_bound':2574,'capacity_blocked_choice':70})
        for v in D['cuts']:
            init=cut_initial(OLD['witnesses'][v['witness']-1]['initial'],v['cut']);a=v['audit'];self.assertEqual(norm(return_audit(init,a['depth'],a['max_agents'])),a);self.assertNotIn('full_return',a['counts'])
    def replay(self,initial,trace,terminal):
        u=Universe.from_state(initial)
        for ev in trace:
            self.assertEqual(digest(u.state()),ev['before']);self.assertIn(tuple(ev['pair']),u.active_pairs());old=set(u.agents)
            self.assertEqual(u.rewrite(*ev['pair']),ev['rule']);self.assertEqual(digest(u.state()),ev['after']);self.assertEqual(sorted(old-set(u.agents)),ev['consumed']);self.assertEqual(sorted(set(u.agents)-old),ev['born']);self.assertEqual(len(u.agents),ev['agents']);self.assertEqual(len(u.wires)//2,ev['wires']);self.assertEqual((len(u.agents)-len(old))%2,0)
        self.assertEqual(u.state(),terminal);return u
    def test_growth_and_witness_replay(self):
        for v in D['closed']:
            for k in ('growth','tight_capacity'):
                a=v[k];u=self.replay(a['initial'],a['trace'],a['terminal']);self.assertTrue(all(ev['rule']=='gamma-delta' for ev in a['trace']));self.assertEqual(len(u.agents),4+2*len(a['trace']));self.assertTrue(a['commutation_choices_remaining'])
            a=v['audit'];ex=a['examples']['full_return'];u=self.replay(a['initial'],ex['trace'],ex['terminal']);s=Universe.from_state(a['initial']);self.assertTrue(verify_mapping(s,u,{int(k):z for k,z in ex['mapping'].items()}));self.assertFalse(set(s.agents)&set(u.agents))
            for label,ex in a['examples'].items():self.replay(a['initial'],ex['trace'],ex['terminal'])
        for v in D['cuts']:
            a=v['audit']
            for ex in a['examples'].values():self.replay(a['initial'],ex['trace'],ex['terminal'])
    def test_service_reproduction(self):
        a=D['service'];self.assertEqual(norm(service_screen(OLD)),a);self.assertEqual(a['counts']['designs'],80);self.assertEqual(a['counts']['quiescent'],80);self.assertFalse(a['successes'])
        for ex in a['examples'].values():self.replay(ex['initial'],ex['trace'],ex['terminal'])
    def test_native_rule_parity(self):
        for a,b in [('gamma','gamma'),('delta','delta'),('epsilon','epsilon'),('gamma','epsilon'),('delta','epsilon'),('gamma','delta')]:
            u=Universe();x=u.new_agent(a);y=u.new_agent(b);u.connect((x,0),(y,0));u.rewrite(x,y);self.assertEqual(len(u.agents)%2,0)
if __name__=='__main__':unittest.main()
