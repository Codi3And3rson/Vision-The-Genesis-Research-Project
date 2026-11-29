import json,unittest
from collections import Counter
from genesis_kernel import Universe
from g082_inverse import ROOT,key,audit_direct
from g081_handoff import audit as carrier_audit
from g083_dormant import walk
from g083_obstruction import postpone
from g064_recurrence import native_step
from g076_boundary import audit as baseline_audit
D=json.loads((ROOT/'g083_results.json').read_text())
class TestG083(unittest.TestCase):
    def test_all_postponements(self):
        for mode,n in [('direct',832),('carrier',16)]:
            w=json.loads((ROOT/f'g082_ancestry_{mode}.json').read_text())['witnesses'];self.assertEqual(len(w),n)
            for x in w:postpone(x,mode)
    def test_exact_native_trace_replay(self):
        for r in D['examples'].values():
            u=Universe.from_state(r['initial'])
            for e in r['events']:self.assertEqual(native_step(u,tuple(e['pair'])),e)
            self.assertEqual(u.state(),r['final']);self.assertIn(tuple(r['omitted_cleanup']),u.active_pairs())
    def test_dormant_unique_candidates_and_screens(self):
        for mode,n in [('direct',2201),('carrier',7544)]:
            d=json.loads((ROOT/f'g083_{mode}.json').read_text());seen=set();c=Counter()
            for row in d['rows']:
                u=Universe.from_state(row['initial']);f=tuple(row['fixtures']);self.assertEqual(u.active_pairs(),[(1,2)])
                k=key(u,f);self.assertNotIn(k,seen);seen.add(k)
                result,trace=walk(u,f,mode);self.assertEqual(result,row['screen']);self.assertEqual(json.loads(json.dumps(trace)),row['trace']);c[result]+=1
            self.assertEqual(len(seen),n);self.assertEqual(sum(c.values()),n)
    def test_full_bounded_audits(self):
        for mode in ('direct','carrier'):
            d=json.loads((ROOT/f'g083_{mode}.json').read_text());c=Counter()
            for row in d['rows']:
                if 'audit' not in row:continue
                u=Universe.from_state(row['initial']);f=tuple(row['fixtures']);r=carrier_audit(u,f,limit=1000) if mode=='carrier' else audit_direct(u,f[0],limit=1000)
                self.assertEqual(r['counts'],row['audit']);self.assertEqual(r['states'],row['states']);c.update(r['counts'])
            self.assertFalse(c['strict']);self.assertEqual(sum('audit' in r for r in d['rows']),d['summary']['full_audits'])
    def test_counts_and_bounds(self):
        for mode in ('direct','carrier'):
            d=json.loads((ROOT/f'g083_{mode}.json').read_text());s=d['summary'];self.assertEqual(s['configurations'],s['rejected']+s['inconclusive']);self.assertEqual(d['winners'],[]);self.assertEqual(d['near'],[])
    def test_baseline(self):
        for r in D['baseline']:
            a=baseline_audit(r['n']);self.assertEqual(a['counts'],r['counts']);self.assertEqual(a['states'],r['states'])
if __name__=='__main__':unittest.main()
