import json,unittest
from collections import Counter
from pathlib import Path
from genesis_kernel import Universe,digest
from g072_economy import world,audit,ROLES,endpoints,receipt_agent
from g066_exchange import loop,induced
from g064_recurrence import verify_mapping
D=json.loads((Path(__file__).resolve().parent/'g072_results.json').read_text())
class TestG072(unittest.TestCase):
    def test_baselines(self):
        for x in D['baseline']:
            n=x['n'];y=audit(n);self.assertEqual(y['counts'],{'strict':160**n});self.assertEqual(y['counts'],x['counts']);self.assertEqual(y['states'],28*n+1);self.assertEqual(y['steps'],[20*n]);self.assertEqual(y['peak'],14*n+7)
    def test_controls(self):
        for x in D['cuts']+D['controls']+D['collector_probes']:
            y=audit(x['n'],x['cut'],x['control'],x['limit']);self.assertEqual(y['counts'],x['counts'])
        self.assertEqual([x['cut'] for x in D['cuts'] if x['counts'].get('strict')],[34]);self.assertEqual(sum((Counter(x['counts']) for x in D['cuts']),Counter()),{'strict':25600,'terminal_reject':110059})
        self.assertTrue(all(not x['counts'].get('strict') for x in D['controls']+D['collector_probes']))
        self.assertEqual([x['control'] for x in D['controls'] if x['counts'].get('node_bound')],['authorization_bypass','receipt_bypass'])
    def test_native_replay(self):
        for group in D.values():
            for x in group:
                for e in x['examples'].values():
                    u=Universe.from_state(x['initial'])
                    for t in e['trace']:
                        self.assertEqual(digest(u.state()),t['before']);self.assertIn(tuple(t['pair']),u.active_pairs());old=set(u.agents);start=u.next_id
                        self.assertEqual(u.rewrite(*t['pair']),t['rule']);self.assertEqual(sorted(old-set(u.agents)),t['consumed']);self.assertEqual(list(range(start,u.next_id)),t['born']);self.assertEqual(digest(u.state()),t['after'])
                    self.assertEqual(u.state(),e['terminal'])
    def test_material_and_receipt_boundaries(self):
        for x in D['baseline']:
            n=x['n'];e=x['examples']['strict'];u=Universe.from_state(x['initial']);r=x['roles'];ids=[r[k] for k in ROLES];original=set(u.agents);target=induced(u,ids);old=set(ids);j=0;recs={};birth={}
            self.assertEqual(len(original),14*n+5);self.assertEqual(len(e['terminal']['agents']),2*n+5);self.assertEqual(sum(len(t['born']) for t in e['trace']),28*n);self.assertEqual(sum(len(t['consumed']) for t in e['trace']),40*n)
            for t in e['trace']:
                s=r['stages'][j];pair=set(t['pair']);self.assertEqual({i:a for i,z in enumerate(r['stages']) if (a:=receipt_agent(u,z)) is not None},recs)
                if s['receipt_trigger'] in pair:self.assertEqual(t['rule'],'gamma-delta');birth[j]=t['born'][0]
                u.rewrite(*t['pair'])
                if j in birth and pair=={birth[j],birth[j]+1}:recs[j]=birth[j]+3;self.assertNotIn(recs[j],original)
                self.assertEqual({i:a for i,z in enumerate(r['stages']) if (a:=receipt_agent(u,z)) is not None},recs)
                nextids=[e['histories'][k][j+1] for k in ROLES]
                if not all(loop(u,a) for a in nextids) or s['auth_collector'] in u.agents:continue
                self.assertIn(j,recs);self.assertTrue(verify_mapping(target,induced(u,nextids),dict(zip(ids,nextids))));self.assertFalse(old&set(u.agents));self.assertFalse(original.intersection(nextids));self.assertEqual([u.wires.get((a,0)) for a in nextids],endpoints(r['stages'][j+1] if j+1<n else None));old=set(nextids);j+=1
            self.assertEqual(j,n);self.assertEqual(len(recs),n)
    def test_independent_literal_schedule(self):
        # Independently derive the stage event DAG, check actual enabled pairs
        # against it and traverse every schedule without memoization (n=1).
        u,r=world(1);s=r['stages'][0];initial_roles=[r[k] for k in ROLES];count=0
        # Events of four serial commutation/cleanup phases, then nested receipt,
        # then final authorization. Each event specifies its prerequisite set.
        deps={};pair={};roles=list(initial_roles)
        prev=set()
        for i,(token,col,actor) in enumerate([('token','collector',roles[0]),('ready_token','ready_collector',roles[1]),('source_token','outcollector',roles[2]),('gate_token','gate_collector',roles[3])]):
            c=f'C{i}';d=f'D{i}';g=f'G{i}';deps[c]=prev;deps[d]={c};deps[g]={c};prev={d,g}
            pair[c]=lambda b,t=token,a=actor:{s[t],a};pair[d]=lambda b,c=c:{b[c],b[c]+1};pair[g]=lambda b,c=c,col=col:{b[c]+2,s[col]}
        deps.update(R=prev,OD={'R'},N={'R'},ND={'N','OD'},NG={'N'},A={'ND','NG'},AD={'A'},AG={'A'})
        pair.update(R=lambda b:{s['receiver'],b['C2']+3},OD=lambda b:{b['R'],b['R']+1},N=lambda b:{b['R']+2,s['receipt_trigger']},ND=lambda b:{b['N'],b['N']+1},NG=lambda b:{b['N']+2,s['receipt_collector']},A=lambda b:{s['auth_token'],roles[4]},AD=lambda b:{b['A'],b['A']+1},AG=lambda b:{b['A']+2,s['auth_collector']})
        def walk(v,done,b):
            nonlocal count
            choices=[e for e,ds in deps.items() if e not in done and ds<=done];native={frozenset(p) for p in v.active_pairs()};expected={frozenset(pair[e](b)) for e in choices};self.assertEqual(native,expected)
            self.assertEqual(receipt_agent(v,s),b['N']+3 if 'ND' in done else None)
            if not choices:
                self.assertEqual(len(done),20);self.assertEqual(v.tick,20);self.assertEqual(len(v.agents),7);self.assertTrue(all(loop(v,b[e]+3) for e in ('C0','C1','R','C3','A')));count+=1;return
            for e in choices:
                w=Universe.from_state(v.state());bb=dict(b);bb[e]=w.next_id;w.rewrite(*sorted(pair[e](b)));walk(w,done|{e},bb)
        walk(u,set(),{});self.assertEqual(count,160)
        # Optional slow verification (passed in the extended run):
        # audit(2,limit=1000000,literal=True) returns {'strict':25600}.
        self.assertEqual(audit(2)['counts'],{'strict':25600})
    def test_collector_and_receipt_scope(self):
        # Receipt anchors are role-relative and the receipt itself is newly born.
        x=D['baseline'][0];u=Universe.from_state(x['initial']);s=x['roles']['stages'][0];self.assertIsNone(receipt_agent(u,s));self.assertEqual(len(D['collector_probes']),6)
        for y in D['collector_probes']:self.assertFalse(y['counts'].get('strict'));self.assertFalse(y['counts'].get('node_bound'))
if __name__=='__main__':unittest.main()
