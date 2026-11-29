import json,unittest
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe,digest
from g071_authorization import world,audit,ROLES,endpoints
from g066_exchange import loop,induced
from g064_recurrence import verify_mapping
D=json.loads((Path(__file__).resolve().parent/'g071_results.json').read_text())
class TestG071(unittest.TestCase):
    def test_baseline(self):
        for x in D['baseline']:
            n=x['n'];y=audit(n)
            self.assertEqual(y['counts'],{'strict':64**n});self.assertEqual(y['counts'],x['counts']);self.assertEqual(y['states'],25*n+1);self.assertEqual(y['steps'],[19*n])
    def test_controls(self):
        for x in D['cuts']+D['controls']:
            y=audit(x['n'],x['cut'],x['control']);self.assertEqual(y['counts'],x['counts'])
        self.assertEqual([x['cut'] for x in D['cuts'] if x['counts'].get('strict')],[45])
        self.assertEqual(sum((Counter(x['counts']) for x in D['cuts']),Counter()),{'strict':4096,'terminal_reject':32875})
        self.assertTrue(all(set(x['counts'])=={'terminal_only'} for x in D['controls']))
    def test_native_replay(self):
        for group in D.values():
            for x in group:
                for e in x['examples'].values():
                    u=Universe.from_state(x['initial'])
                    for t in e['trace']:
                        self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id
                        self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
                    self.assertEqual(u.state(),e['terminal'])
    def test_boundaries_and_receipt_provenance(self):
        for x in D['baseline']:
            u=Universe.from_state(x['initial']);r=x['roles'];e=x['examples']['strict'];ids=[r[k] for k in ROLES];target=induced(u,ids);original=set(u.agents);old=set(ids);j=0;recs=set()
            for t in e['trace']:
                s=r['stages'][j];before={i for i,z in enumerate(r['stages']) if u.wires.get((z['receipt'][0],1))==(z['receipt'][1],1)}
                self.assertEqual(before,recs)
                u.rewrite(*t['pair']);after={i for i,z in enumerate(r['stages']) if u.wires.get((z['receipt'][0],1))==(z['receipt'][1],1)}
                if set(t['pair'])==set(s['finish']):recs.add(j)
                self.assertEqual(after,recs)
                nextids=[e['histories'][k][j+1] for k in ROLES]
                if not all(loop(u,a) for a in nextids) or s['auth_collector'] in u.agents:continue
                self.assertIn(j,recs);self.assertTrue(verify_mapping(target,induced(u,nextids),dict(zip(ids,nextids))));self.assertFalse(old&set(u.agents));self.assertFalse(original.intersection(nextids))
                self.assertEqual([u.wires.get((a,0)) for a in nextids],endpoints(r['stages'][j+1] if j+1<x['n'] else None));old=set(nextids);j+=1
            self.assertEqual(j,x['n'])
    def test_resources(self):
        for x in D['baseline']:
            n=x['n'];e=x['examples']['strict'];self.assertEqual(len(x['initial']['agents']),16*n+5);self.assertEqual(len(e['terminal']['agents']),2*n+5);self.assertEqual(sum(len(t['born']) for t in e['trace']),24*n);self.assertEqual(sum(len(t['consumed']) for t in e['trace']),38*n);self.assertEqual(x['peak'],16*n+7)
    def test_independent_literal_enumeration(self):
        # The native schedule must complete each stage before the next. Check
        # active pairs against the exact phase and native birth IDs without memoization.
        for n in (1,2):
            u,r=world(n);count=0
            def walk(v,roles,stage,phase,cleanup,outputs,receipts):
                nonlocal count
                pairs=v.active_pairs()
                if not pairs:
                    self.assertEqual(stage,n);self.assertEqual(v.tick,19*n);self.assertEqual(len(v.agents),2*n+5);self.assertTrue(all(loop(v,a) for a in roles));count+=1;return
                self.assertLess(stage,n);s=r['stages'][stage]
                for i,z in enumerate(r['stages']):self.assertEqual(v.wires.get((z['receipt'][0],1))==(z['receipt'][1],1),i in receipts)
                # Six commutations separated by their two cleanup choices; the
                # record annihilation is between commutations 5 and 6.
                spec=[(s['token'],roles[0],s['collector'],0),(s['ready_token'],roles[1],s['ready_collector'],1),(s['source_token'],roles[2],s['outcollector'],None),(s['gate_token'],roles[3],s['gate_collector'],3),(s['receiver'],outputs,s['receipt_collector'],2),(s['auth_token'],roles[4],s['auth_collector'],4)]
                if phase==5 and cleanup is None and stage not in receipts:
                    self.assertEqual({frozenset(p) for p in pairs},{frozenset(s['finish'])})
                    w=Universe.from_state(v.state());w.rewrite(*pairs[0]);walk(w,roles,stage,phase,None,outputs,receipts|{stage});return
                token,actor,col,k=spec[phase]
                if cleanup is None:
                    self.assertEqual({frozenset(p) for p in pairs},{frozenset((token,actor))});self.assertTrue(loop(v,actor));b=v.next_id
                    rr=list(roles);oo=outputs
                    if k is None:oo=b+3
                    else:rr[k]=b+3
                    w=Universe.from_state(v.state());w.rewrite(*pairs[0]);walk(w,rr,stage,phase,({frozenset((b,b+1)),frozenset((b+2,col))}),oo,receipts);return
                self.assertEqual({frozenset(p) for p in pairs},cleanup)
                for p in pairs:
                    w=Universe.from_state(v.state());w.rewrite(*p);left=cleanup-{frozenset(p)}
                    if left:walk(w,roles,stage,phase,left,outputs,receipts)
                    elif phase==5:
                        self.assertTrue(all(loop(w,a) for a in roles));walk(w,roles,stage+1,0,None,None,receipts)
                    else:walk(w,roles,stage,phase+1,None,outputs,receipts)
            walk(u,[r[k] for k in ROLES],0,0,None,None,set());self.assertEqual(count,64**n)
if __name__=='__main__':unittest.main()
