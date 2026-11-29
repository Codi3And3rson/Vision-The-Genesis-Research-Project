import json,unittest
from collections import Counter
from g084_later import ROOT,audit,world,loop,receipt_shape
from g084_experiment import VARIANTS,poset,replay
from genesis_kernel import Universe
D=json.loads((ROOT/'g084_results.json').read_text())

class TestG084(unittest.TestCase):
    def test_baselines(self):
        for name,(c,r) in VARIANTS.items():
            for a in D['variants'][name]:
                b=audit(a['n'],c,record=r)
                self.assertEqual(b['counts'],a['counts']);self.assertEqual(b['states'],a['states']);self.assertEqual(b['peak'],a['peak'])
                u,m=world(a['n'],c,record=r);self.assertEqual(u.active_pairs(),[(m['core'],m['stages'][0]['t'])])
    def test_literal_one_stage(self):
        # Independent nonmemoized native enumeration, no phase scheduler.
        for name,(c,r) in VARIANTS.items():
            u,m=world(1,c,record=r);s=m['stages'][0];floor=u.next_id;counts=Counter()
            def visit(v,ev,received):
                ps=v.active_pairs()
                for p in ps:
                    if c and s['y'] in p:
                        self.assertEqual(set(p),{m['source'],s['y']});self.assertTrue(loop(v,ev['h'],'delta'));self.assertFalse({ev['t'],ev['t']+1}&v.agents.keys())
                    if c and s['x'] in p:
                        self.assertTrue(loop(v,ev['a']+3,'gamma'));self.assertTrue(loop(v,ev['h'],'delta'));self.assertEqual(set(p),{s['x'],ev['a']+3})
                if not ps:
                    expected={ev['h']};self.assertTrue(loop(v,ev['h'],'delta'));self.assertGreater(ev['h'],ev['t']+3);self.assertFalse({ev['t'],ev['t']+1}&v.agents.keys())
                    if c:
                        src=ev['x' if r else 'y']+3;expected.add(src);self.assertTrue(loop(v,src,'gamma'));self.assertTrue(received)
                    if r:
                        self.assertEqual(receipt_shape(v,s['m']),ev['rc']+3);expected|={s['m'],ev['rc']+3}
                    self.assertEqual(set(v.agents),expected);counts['strict']+=1;return
                for p in ps:
                    ee=dict(ev);w=Universe.from_state(v.state())
                    if {v.agents[a] for a in p}=={'gamma','delta'}:
                        for k in ('t','h','y','a','x','rc'):
                            if s.get(k) in p:ee[k]=v.next_id
                    w.rewrite(*p);visit(w,ee,received or s.get('x') in p)
            visit(u,{},False);self.assertEqual(dict(counts),D['variants'][name][0]['counts'])
    def test_native_trace_and_resources(self):
        for name in VARIANTS:
            for a in D['variants'][name]:
                p=replay(a);self.assertEqual(p['initial_agents']+p['births']-p['consumed'],p['final_agents'])
            p=replay(D['variants'][name][-1]);self.assertEqual(p['rewrites'],{'direct':112,'carrier':208,'receipt':288}[name]);self.assertEqual(len(p['received']),0 if name=='direct' else 16);self.assertEqual(len(p['receipts']),16 if name=='receipt' else 0)
    def test_poset_and_native_last_event(self):
        self.assertEqual(poset(),{'all':48,'closure_and_handoff_same_last_step':36,'delta_cleanup_last':12})
        u,m=world(2);s=m['stages'][0];t=m['stages'][1]['t'];counts=Counter()
        def visit(v,ev):
            if any(t in p for p in v.active_pairs()):
                self.assertTrue(loop(v,ev['h'],'delta'));self.assertEqual(v.tick,7);counts['all']+=1;return
            for p in v.active_pairs():
                w=Universe.from_state(v.state());ee=dict(ev)
                for k in ('t','h'):
                    if s[k] in p:ee[k]=v.next_id
                before=loop(v,ee.get('h',-1),'delta');w.rewrite(*p)
                if any(t in q for q in w.active_pairs()):counts['delta_cleanup_last' if before else 'closure_and_handoff_same_last_step']+=1
                visit(w,ee)
        visit(u,{});self.assertEqual(dict(counts),poset())
    def test_all_controls(self):
        for name,a in D['controls'].items():
            b=audit(a['n'],a['carrier'],record=a['record'],bypass=a['bypass'],limit=2000);self.assertEqual(b['counts'],a['counts']);self.assertFalse(b['counts'].get('strict'));self.assertFalse(any('bound' in k for k in b['counts']))
    def test_wire_cuts(self):
        for name,rows in D['cuts'].items():
            good=[]
            for a in rows:
                b=audit(2,a['carrier'],cut=a['cut'],record=a['record'],limit=2000);self.assertEqual(b['counts'],a['counts']);self.assertFalse(any('bound' in k for k in b['counts']))
                if b['counts'].get('strict'):good.append(a['cut'])
            self.assertEqual(good,{'direct':[12,16],'carrier':[27],'receipt':[37]}[name])
if __name__=='__main__':unittest.main()
