import unittest,json
from collections import Counter
from g082_inverse import ROOT,target,inverse_ann,inverse_comm,key,audit_direct
from g081_handoff import audit as carrier_audit
from g082_results import select
from genesis_kernel import Universe
from g064_recurrence import native_step
D=json.loads((ROOT/'g082_results.json').read_text())
class TestG082(unittest.TestCase):
    def test_inverse_two_wire_roundtrip(self):
        for carrier in (False,True):
            t,f,x,y=target(carrier);ks=set()
            for v,p in inverse_ann(t,x,y):
                ks.add(key(v,f));v.rewrite(*p);self.assertEqual(key(v,f),key(t,f))
            self.assertEqual(len(ks),8)
    def test_inverse_commutation(self):
        u=Universe(capacity=64,fuel=32)
        for k in ('gamma','delta','gamma','delta','gamma','delta'):u.new_agent(k)
        u.connect((1,0),(2,0))
        for j,p in enumerate(((1,1),(1,2),(2,1),(2,2)),3):u.connect(p,(j,1))
        start=key(u,(3,4,5,6));u.rewrite(1,2);end=key(u,(3,4,5,6));vs=list(inverse_comm(u,(3,4,5,6)));self.assertTrue(vs)
        for v,p in vs:
            self.assertEqual(key(v,(3,4,5,6)),start);v.rewrite(*p);self.assertEqual(key(v,(3,4,5,6)),end)
    def test_all_candidate_audits(self):
        for name in ('direct','carrier','ancestry_direct','ancestry_carrier'):
            d=json.loads((ROOT/f'g082_{name}.json').read_text());self.assertEqual(len(d['rows']),d['summary']['candidates'])
            for r in d['rows']:
                u=Universe.from_state(r['initial']);a=carrier_audit(u,tuple(r['fixtures']),limit=1200) if name.endswith('carrier') else audit_direct(u,r['fixtures'][0]);self.assertEqual(a['counts'],r['counts']);self.assertEqual(a['states'],r['states'])
    def test_literal_and_coupling(self):
        for w in D['witnesses']:
            self.assertEqual(json.loads(json.dumps(select(w['mode']))),w)
            u=Universe.from_state(w['initial']);a=audit_direct(u,3,literal=True) if w['mode']=='direct' else carrier_audit(u,(3,4,5,6),limit=1200,literal=True);self.assertEqual(a['counts'],w['counts'])
            pre=Universe.from_state(w['before_coupling']);post=Universe.from_state(w['after_coupling']);s=w['successor'];self.assertNotEqual(pre.wires.get((s,1)),(s,2));self.assertEqual(post.wires[(s,1)],(s,2));self.assertEqual(w['coupling_rule'],'gamma-gamma')
            if w['mode']=='carrier':self.assertEqual(Counter(e['rule'] for e in w['traces']['strict']['events'])['gamma-delta'],2)
    def test_trace_replay(self):
        for w in D['witnesses']:
            for tr in w['traces'].values():
                u=Universe.from_state(w['initial'])
                for e in tr['events']:self.assertEqual(native_step(u,tuple(e['pair'])),e)
                self.assertEqual(u.state(),tr['final'])
    def test_wire_cuts(self):
        for w,c in zip(D['witnesses'],D['controls']):
            for r in c['rows']:
                i=r['cut'];s=w['initial'];u=Universe.from_state(dict(s,wires=[e for j,e in enumerate(s['wires']) if j!=i]));a=audit_direct(u,3) if w['mode']=='direct' else carrier_audit(u,(3,4,5,6),limit=1200);self.assertEqual(a['counts'],r['counts']);self.assertFalse(a['counts'].get('strict'))
if __name__=='__main__':unittest.main()
