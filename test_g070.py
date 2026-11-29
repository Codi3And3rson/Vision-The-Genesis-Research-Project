import json,unittest
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe,digest
from g070_readiness import world,audit,ROLES
from g066_exchange import loop,induced
from g064_recurrence import verify_mapping
D=json.loads((Path(__file__).resolve().parent/'g070_results.json').read_text())
class TestG070(unittest.TestCase):
    def test_baseline_and_economy(self):
        for x in D['baseline']+D['economy']:
            n=x['n'];r=x['record'];y=audit(n,record=r)
            self.assertEqual(y['counts'],{'strict':32**n});self.assertEqual(y['counts'],x['counts']);self.assertEqual(y['states'],(21 if r else 20)*n+1);self.assertEqual(y['steps'],[(16 if r else 15)*n])
    def test_controls(self):
        for x in D['cuts']+D['bypasses']+D['compact']:
            y=audit(x['n'],x['cut'],x['bypass'],x['record'],compact=x['compact']);self.assertEqual(y['counts'],x['counts'])
        self.assertEqual(sum((Counter(x['counts']) for x in D['cuts']),Counter()),{'terminal_reject':9291,'strict':1024})
        self.assertEqual([x['cut'] for x in D['cuts'] if x['counts'].get('strict')],[29])
        self.assertEqual([x['counts'] for x in D['bypasses']],[{'terminal_only':114342272},{'terminal_only':2019929280},{'terminal_only':7915904}])
        self.assertEqual(len(D['compact']),24);self.assertEqual(sum((Counter(x['counts']) for x in D['compact']),Counter()),{'terminal_only':566102112,'terminal_reject':2624})
    def test_native_replay(self):
        for group in D.values():
            for x in group:
                for e in x['examples'].values():
                    u=Universe.from_state(x['initial'])
                    for t in e['trace']:
                        self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id
                        self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
                    self.assertEqual(u.state(),e['terminal'])
    def test_role_relative_restoration(self):
        for x in D['baseline']+D['economy']:
            u=Universe.from_state(x['initial']);r=x['roles'];e=x['examples']['strict'];ids=[r[k] for k in ROLES];target=induced(u,ids);original=set(u.agents);old=set(ids);j=0
            for t in e['trace']:
                u.rewrite(*t['pair']);s=r['stages'][j];nextids=[e['histories'][k][j+1] for k in ROLES]
                # Boundary reached exactly when all four new loops and receipt
                # completion/record exist, regardless of cleanup ordering.
                if not all(loop(u,a) for a in nextids) or s['receipt_collector'] in u.agents or any(a in u.agents for a in s['finish']):continue
                self.assertTrue(verify_mapping(target,induced(u,nextids),dict(zip(ids,nextids))));self.assertFalse(old&set(u.agents));self.assertFalse(original.intersection(nextids))
                ns=r['stages'][j+1] if j+1<x['n'] else None
                self.assertEqual([u.wires.get((a,0)) for a in nextids],[(ns['token'],0),(ns['collector'],2),(ns['ready_collector'],1),(ns['outcollector'],1)] if ns else [None]*4)
                if s['receipt']:self.assertEqual(u.wires.get((s['receipt'][0],1)),(s['receipt'][1],1))
                old=set(nextids);j+=1
            self.assertEqual(j,x['n'])
    def test_resources(self):
        for x in D['baseline']+D['economy']:
            n=x['n'];r=x['record'];e=x['examples']['strict'];self.assertEqual(len(x['initial']['agents']),(14 if r else 10)*n+4);self.assertEqual(len(e['terminal']['agents']),(2 if r else 0)*n+4);self.assertEqual(sum(len(t['born']) for t in e['trace']),20*n);self.assertEqual(sum(len(t['consumed']) for t in e['trace']),(32 if r else 30)*n);self.assertEqual(x['peak'],(14 if r else 10)*n+6)
    def test_literal_schedule_enumeration(self):
        # Independent literal traversal for one and two stages; checks enabled
        # next input, source, receiver against live role histories and cleanup.
        for record in (True,False):
            for n in (1,2):
                u,r=world(n,record=record);count=0
                def walk(v,h,o):
                    nonlocal count
                    pairs=v.active_pairs()
                    if not pairs:
                        self.assertEqual(v.tick,(16 if record else 15)*n);self.assertEqual(len(v.agents),(2 if record else 0)*n+4);self.assertTrue(all(loop(v,a[-1]) and len(a)==n+1 for a in h));count+=1;return
                    for p in pairs:
                        pp=set(p);hh=[list(x) for x in h];oo=list(o)
                        for i,s in enumerate(r['stages']):
                            if s['token'] in pp:
                                self.assertEqual(pp,{s['token'],h[0][i]});self.assertTrue(all(loop(v,x[i]) for x in h))
                                if i:
                                    prev=r['stages'][i-1];self.assertNotIn(prev['receipt_collector'],v.agents)
                                    if record:self.assertEqual(v.wires.get((prev['receipt'][0],1)),(prev['receipt'][1],1))
                            if s['ready_token'] in pp:
                                self.assertEqual(pp,{s['ready_token'],h[1][i]});self.assertTrue(loop(v,h[0][i+1]));self.assertNotIn(s['collector'],v.agents)
                            if s['source_token'] in pp:
                                self.assertEqual(pp,{s['source_token'],h[2][i]});self.assertTrue(loop(v,h[1][i+1]));self.assertNotIn(s['ready_collector'],v.agents);oo.append(v.next_id+3)
                            if s['gate_token'] in pp:
                                self.assertEqual(pp,{s['gate_token'],h[3][i]});self.assertTrue(loop(v,o[i]));self.assertNotIn(s['outcollector'],v.agents)
                            if s['receiver'] in pp:
                                self.assertEqual(pp,{s['receiver'],o[i]});self.assertTrue(loop(v,h[3][i+1]));self.assertNotIn(s['gate_collector'],v.agents)
                            for k,t in enumerate(('token','ready_token','receiver','gate_token')):
                                if s[t] in pp:hh[k].append(v.next_id+3)
                        w=Universe.from_state(v.state());w.rewrite(*p);walk(w,hh,oo)
                walk(u,[[r[k]] for k in ROLES],[]);self.assertEqual(count,32**n)
if __name__=='__main__':unittest.main()
