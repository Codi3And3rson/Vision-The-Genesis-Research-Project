import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe,digest
from g069_gate import world,audit
from g066_exchange import loop,induced
from g064_recurrence import verify_mapping
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'g069_results.json').read_text())
class TestG069(unittest.TestCase):
    def test_baselines(self):
        for x in D['baseline']:
            y=audit(x['n']);n=x['n'];self.assertEqual(y['counts'],{'strict':16**n});self.assertEqual(y['states'],18*n+1);self.assertEqual(y['steps'],[14*n]);self.assertEqual(y['counts'],x['counts'])
    def test_controls(self):
        for x in D['cuts']+D['bypasses']:
            self.assertEqual(audit(x['n'],x['cut'],x['bypass'])['counts'],x['counts'])
        self.assertEqual([x['cut'] for x in D['cuts'] if x['counts'].get('strict')],[20,24])
        self.assertEqual(sum((Counter(x['counts']) for x in D['cuts']),Counter()),{'strict':512,'terminal_reject':2423})
        self.assertEqual([x['counts'] for x in D['bypasses']],[{'terminal_only':10566336},{'terminal_only':1252560}])
    def test_native_replay(self):
        for x in D['baseline']+D['cuts']+D['bypasses']:
            for e in x['examples'].values():
                u=Universe.from_state(x['initial'])
                for t in e['trace']:
                    self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id
                    self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
                self.assertEqual(u.state(),e['terminal'])
    def test_role_relative_restoration(self):
        for x in D['baseline']:
            u=Universe.from_state(x['initial']);r=x['roles'];e=x['examples']['strict'];roles=[r['core'],r['source'],r['gate']];target=induced(u,roles);original=set(u.agents);j=0;old=set(roles)
            for t in e['trace']:
                u.rewrite(*t['pair'])
                if set(t['pair'])==set(r['stages'][j]['finish']):
                    ids=[e[k][j+1] for k in ('cores','sources','gates')];self.assertTrue(verify_mapping(target,induced(u,ids),dict(zip(roles,ids))));self.assertFalse(old&set(u.agents));self.assertFalse(original.intersection(ids))
                    s=r['stages'][j+1] if j+1<x['n'] else None
                    self.assertEqual([u.wires.get((a,0)) for a in ids],[(s['token'],0),(s['ready'][0],2),(s['outcollector'],1)] if s else [None]*3)
                    old=set(ids);j+=1
            self.assertEqual(j,x['n'])
    def test_resource_accounting(self):
        for x in D['baseline']:
            n=x['n'];e=x['examples']['strict'];self.assertEqual(len(x['initial']['agents']),14*n+3);self.assertEqual(len(e['terminal']['agents']),2*n+3);self.assertEqual(sum(len(t['born']) for t in e['trace']),16*n);self.assertEqual(sum(len(t['consumed']) for t in e['trace']),28*n);self.assertEqual(x['peak'],14*n+5)
    def test_independent_unmemoized_schedules(self):
        # Independent literal traversal, checking every branch and enabled receiver
        # against tracked gate newborn, not relying on the memoized audit.
        for n in (1,2):
            u,r=world(n);count=0
            def walk(v,gates,outputs):
                nonlocal count
                pairs=v.active_pairs()
                if not pairs:
                    self.assertEqual(v.tick,14*n);self.assertEqual(len(v.agents),2*n+3);self.assertEqual(len(gates),n+1);self.assertTrue(loop(v,gates[-1]));count+=1;return
                for p in pairs:
                    gg=list(gates);oo=list(outputs)
                    for i,s in enumerate(r['stages']):
                        if s['receiver'] in p:
                            self.assertEqual(set(p),{s['receiver'],outputs[i]});self.assertTrue(loop(v,outputs[i]));self.assertTrue(loop(v,gates[i+1]));self.assertNotIn(s['gate_collector'],v.agents)
                        if s['gate_token'] in p:
                            self.assertEqual(set(p),{s['gate_token'],gates[i]});self.assertTrue(loop(v,outputs[i]));self.assertTrue(loop(v,gates[i]));gg.append(v.next_id+3)
                        if s['source_token'] in p:oo.append(v.next_id+3)
                    w=Universe.from_state(v.state());w.rewrite(*p);walk(w,gg,oo)
            walk(u,[r['gate']],[]);self.assertEqual(count,16**n)
if __name__=='__main__':unittest.main()
