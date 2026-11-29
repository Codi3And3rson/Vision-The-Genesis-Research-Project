import unittest,json
from pathlib import Path
from collections import Counter
from genesis_kernel import Universe
from g077_synthesis import (audit,candidates,tree_candidates,from_tree,calibration,replay)
from g076_boundary import audit as parent_audit
ROOT=Path(__file__).parent
D=json.loads((ROOT/'g077_results.json').read_text())
T=json.loads((ROOT/'g077_tree.json').read_text())
F=json.loads((ROOT/'g077_search.json').read_text())
class TestG077(unittest.TestCase):
    def test_fixed_input_reproduction(self):
        for (ks,nf,edges,u),row in zip(candidates(),F['rows'],strict=True):
            self.assertEqual(json.loads(json.dumps((ks,nf,edges))),[row['kinds'],row['free'],row['edges']]);a=audit(u);self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],row['states'])
        self.assertEqual(len(F['rows']),3168)
    def test_tree_reproduction(self):
        seen=set();counts=Counter();states=0
        for (ks,edges,u),row in zip(tree_candidates(),T['rows'],strict=True):
            self.assertEqual(json.loads(json.dumps((ks,edges))),[row['kinds'],row['edges']]);key=(ks,edges);self.assertNotIn(key,seen);seen.add(key);a=audit(u);self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],row['states']);counts.update(a['counts']);states+=a['states'];self.assertNotEqual(sum(a['counts'].values()),a['counts'].get('strict_parallel',0)+a['counts'].get('strict_serial',0))
        self.assertEqual(len(seen),17280);self.assertEqual(counts,{'terminal_reject':22368,'unsafe_prefix':18688,'strict_parallel':480});self.assertEqual(states,67912)
    def test_calibration_and_cuts(self):
        self.assertEqual(audit(calibration())['counts'],{'strict_serial':10});self.assertEqual(audit(calibration(),literal=True)['counts'],{'strict_serial':10})
        for row in D['calibration_cuts']:
            a=audit(calibration(),cut=row['cut']);self.assertEqual(a['counts'],row['counts']);self.assertNotIn('strict_serial',a['counts']);self.assertNotIn('strict_parallel',a['counts'])
    def test_mixed_witness(self):
        a=audit(from_tree(D['selected_mixed']),literal=True);self.assertEqual(a['counts'],{'unsafe_prefix':8,'strict_parallel':12})
        for label,e in a['examples'].items():self.assertEqual(replay(a['initial'],e['pairs'])['final'],e['state'])
        e=a['examples']['unsafe_prefix'];u=Universe.from_state(e['state']);self.assertTrue(any(8 in p for p in u.active_pairs()))
    def test_parent_baseline(self):
        for row in D['baseline']:
            n=row['n'];a=parent_audit(n);self.assertEqual(a['counts'],{'strict':400**n});self.assertEqual(a['states'],row['states']);self.assertEqual(a['steps'],[23*n])
    def test_tree_cover_fixed(self):
        # Every fixed-input graph occurs in the independent family after symbol-preserving relabeling.
        from itertools import permutations
        trees={(tuple(r['kinds']),tuple(tuple(tuple(p) for p in e) for e in r['edges'])) for r in T['rows']}
        for r in F['rows']:
            kinds=('delta',*r['kinds']);order=tuple(sorted(kinds,key=('gamma','delta','epsilon').index));edges=[((1,0),(3,0)),*r['edges']];codes=[]
            for perm in permutations((3,4,5)):
                if any(kinds[a-3]!=order[b-3] for a,b in zip((3,4,5),perm)):continue
                m=dict(zip((3,4,5),perm));codes.append(tuple(sorted(tuple(sorted((m.get(a,a),p) for a,p in e)) for e in edges)))
            self.assertTrue((order,min(codes)) in trees)
if __name__=='__main__':unittest.main()
