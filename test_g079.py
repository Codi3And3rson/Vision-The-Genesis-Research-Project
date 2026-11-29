import json,unittest
from collections import Counter
from g079_sharing import *
D=json.loads((ROOT/'g079_results.json').read_text())
def normalized(v):return json.loads(json.dumps(v))
class TestG079(unittest.TestCase):
    def test_calibration_and_literal(self):
        a=audit(base());self.assertEqual(a['counts'],{'strict':400});self.assertEqual(a['states'],35);self.assertEqual(a['best']['tick'],23)
        self.assertEqual(audit(base(),literal=True)['counts'],a['counts'])
        e=a['examples']['strict'];u=Universe.from_state(a['initial'])
        for p in e['pairs']:u.rewrite(*p)
        self.assertEqual(u.state(),e['state']);self.assertEqual(u.active_pairs(),[tuple(sorted((e['core'],26)))])
        self.assertEqual(len(u.agents),12)
    def test_search_reproduction(self):
        seen=set();sums={};progress=Counter()
        for (family,k,e,dead,edge,flip),row in zip(candidates(),D['search']['rows'],strict=True):
            self.assertEqual(normalized(dict(family=family,kinds=k,edges=e,deleted=dead,extra_edge=edge,flips=flip)),{q:row[q] for q in ('family','kinds','edges','deleted','extra_edge','flips')})
            self.assertNotIn(key(k,e),seen);seen.add(key(k,e));self.assertTrue(connected(k,e));self.assertEqual(len(k),24);self.assertEqual(len(e),30)
            a=audit(build(k,e));self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],row['states']);self.assertEqual(a['reasons'],row['reasons']);self.assertEqual(a['best']['stage'],row['progress']);self.assertEqual(a['best']['tick'],row['safe_tick'])
            c=sums.setdefault(family,Counter());c.update(a['counts']);c['states']+=a['states'];c['configurations']+=1;progress.update([str(row['progress'])])
        self.assertEqual(len(seen),15872);self.assertEqual(sums,D['search']['summaries']);self.assertEqual(progress,D['search']['progress']);self.assertEqual(sums['direct']['strict']+sums['extra_sample']['strict'],0)
        self.assertEqual(sum(1 for _ in layouts()),352);self.assertEqual(sum(1 for _ in layouts(True)),24639)
    def test_best_replay_and_unsafe_branches(self):
        b=D['search']['best']['audit'];v=Universe.from_state(b['initial'])
        for p in b['best']['pairs']:v.rewrite(*p)
        self.assertEqual(v.state(),b['best']['state']);self.assertEqual(v.active_pairs(),[(11,38),(13,37)]);self.assertTrue(all(loop(v,a) for a in (30,33,37,38)))
        r=clone(v);r.rewrite(11,38);self.assertIn((3,16),r.active_pairs());self.assertIn(4,r.agents)
        self.assertEqual(b['counts'],{'unsafe_prefix':46});self.assertEqual(b['best']['stage'],3)
    def test_cuts(self):
        total=Counter()
        for i,row in enumerate(D['calibration_cuts']):
            a=audit(build(BASE.agents,[e for j,e in enumerate(EDGES) if i!=j]));self.assertEqual(a['counts'],row['counts']);total.update(a['counts'])
        self.assertEqual(total,{'terminal_reject':1722,'unsafe_prefix':1083});self.assertEqual(len(EDGES),33)
    def test_boundary_graph_and_budget(self):
        self.assertEqual([e for e in EDGES if cross(*e)],[((3,0),(11,1)),((6,2),(21,1)),((11,2),(12,0))]);self.assertEqual(len(BASE.agents),26);self.assertEqual(len(BASE.agents)-5-5,16)
        # With the five self-loops removed, the graph has cycle rank 3 (base)
        # or 2 (reduced), since all candidates are connected and have 30 edges.
        self.assertEqual((33-5)-26+1,3);self.assertEqual((30-5)-24+1,2)
    def test_integrated_baseline(self):
        for r in D['baseline']:
            n=r['n'];a=parent_audit(n);self.assertEqual(a['counts'],{'strict':400**n});self.assertEqual(a['states'],r['states']);self.assertEqual(a['steps'],[23*n])
if __name__=='__main__':unittest.main()
