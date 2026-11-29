import json,unittest
from collections import Counter
from g080_encodings import *
D=json.loads((ROOT/'g080_results.json').read_text())
class TestG080(unittest.TestCase):
    def test_calibration(self):
        a=audit(calibration());self.assertEqual(a['counts'],{'strict':10});self.assertEqual(a['states'],14)
        self.assertEqual(audit(calibration(),literal=True)['counts'],a['counts'])
    def test_delta_native_turnover(self):
        a=delta_probe();self.assertEqual(len(a['paths']),2);self.assertTrue(all(p['strict'] for p in a['paths']))
        for p in a['paths']:
            u=Universe.from_state(a['initial']);target=induced(u,[1])
            for pair in p['pairs']:u.rewrite(*pair)
            self.assertEqual(u.state(),p['final']);self.assertTrue(verify_mapping(target,induced(u,[p['successor']]),{1:p['successor']}))
        u=Universe.from_state(a['initial']);u.rewrite(1,2);u.rewrite(7,8)
        self.assertEqual(u.wires[(5,1)],(6,2));self.assertEqual(u.wires[(5,2)],(6,1))
    def test_active_counterexample(self):
        p=delta_probe(True)['paths'];self.assertEqual(len(p),1);self.assertTrue(p[0]['early']);self.assertFalse(p[0]['strict']);self.assertEqual(p[0]['pairs'],[(1,2)])
    def test_archived_counts(self):
        c=Counter();rejected=0;unknown=0
        for part in D['parts']:
            s=Counter();self.assertEqual(len(part['rows']),part['sample_size']);self.assertEqual(len({r['template'] for r in part['rows']}),len(part['rows']))
            for r in part['rows']:
                s.update(r['counts']);s['states']+=r['states'];s['configurations']+=1
                if r['counts'].get('strict'):s['any_strict']+=1
                bad=r['counts'].get('terminal_reject',0)+r['counts'].get('unsafe_prefix',0);bounds=sum(r['counts'].get(k,0) for k in ('node_bound','capacity_bound','fuel_bound'))
                rejected+=bool(bad);unknown+=bool(bounds and not bad)
                self.assertTrue(bad or bounds)
            self.assertEqual(s,Counter(part['summary']));c.update(s)
        self.assertEqual((c['configurations'],c['states'],rejected,unknown),(79720,574865,79230,490))
    def test_replay_stratified(self):
        ts=D['templates'];self.assertEqual(len(ts),17280)
        for part in D['parts']:
            rows=part['rows'];enc=part['encoding']
            for r in [rows[i] for i in range(0,len(rows),max(1,len(rows)//24))]:
                t=ts[r['template']];u=make(t['kinds'],[tuple(map(tuple,e)) for e in t['edges']],enc);a=audit(u,limit=part['node_limit'])
                self.assertEqual(a['counts'],r['counts']);self.assertEqual(a['states'],r['states'])
    def test_inherited_baseline(self):
        for r in D['baseline']:
            a=parent_audit(r['n']);self.assertEqual(a['counts'],{'strict':400**r['n']});self.assertEqual(a['states'],r['states'])
if __name__=='__main__':unittest.main()
