import json, unittest
from collections import Counter
from g078_downstream import *
D=json.loads((ROOT/'g078_results.json').read_text())
def rowkey(kinds,edges):return tuple(sorted((int(k),v) for k,v in kinds.items())),normalize(tuple(tuple(p) for p in e) for e in edges)
class TestG078(unittest.TestCase):
    def test_reduced_search(self):
        self.reproduce(reductions(),D['search']['reduced'],2944,12711,{'unsafe_prefix':8338,'terminal_reject':392})
    def test_independent_search(self):
        self.reproduce(random_trees(),D['search']['independent'],12000,20146,{'unsafe_prefix':16340,'terminal_reject':792})
        a,b=({rowkey(r['kinds'],r['edges']) for r in D['search'][k]['rows']} for k in ('reduced','independent'))
        self.assertFalse(a&b)
    def reproduce(self,gen,data,n,states,counts):
        seen=set();c=Counter();s=0
        for (k,e),row in zip(gen,data['rows'],strict=True):
            key=rowkey(k,e);self.assertEqual(key,rowkey(row['kinds'],row['edges']));self.assertNotIn(key,seen);seen.add(key)
            self.assertTrue(connected(k,e));self.assertEqual(len(e),15);self.assertEqual(len(k),7)
            a=audit(build(k,e),limit=1000);self.assertEqual(a['counts'],row['counts']);self.assertEqual(a['states'],row['states']);self.assertEqual(a['reasons'],row['reasons']);c.update(a['counts']);s+=a['states']
        self.assertEqual(len(seen),n);self.assertEqual(c,counts);self.assertEqual(s,states)
    def test_calibration_and_replay(self):
        a=audit(build(BASE_KINDS,BASE_EDGES));b=audit(build(BASE_KINDS,BASE_EDGES),literal=True)
        self.assertEqual(a['counts'],{'strict':40});self.assertEqual(a['counts'],b['counts']);self.assertEqual(a['states'],22)
        u=Universe.from_state(a['initial']);ex=a['examples']['strict']
        for p in ex['pairs']:u.rewrite(*p)
        self.assertEqual(u.state(),ex['state']);self.assertEqual(u.active_pairs(),[(8,9)]);self.assertEqual(u.tick,14)
    def test_cuts(self):
        c=Counter()
        for i,row in enumerate(D['calibration_cuts']):
            a=audit(build(BASE_KINDS,BASE_EDGES,cut=i));self.assertEqual(a['counts'],row['counts']);c.update(a['counts'])
        self.assertEqual(c,{'terminal_reject':168,'unsafe_prefix':84})
    def test_tail_bound(self):
        a=tail_evidence();self.assertEqual(json.loads(json.dumps(a)),D['tail']);self.assertEqual(a['minimum_connected_helpers'],5);self.assertEqual(a['whole_downstream_minimum_helpers'],7);self.assertEqual(len(a['edges']),11)
        for e in range(4):self.assertLess(3*3-2*e+7,2*(3+7-1))
    def test_integrated_baseline(self):
        for r in D['baseline']:
            n=r['n'];a=integrated_audit(n);self.assertEqual(a['counts'],{'strict':400**n});self.assertEqual(a['states'],r['states']);self.assertEqual(a['steps'],[23*n])
if __name__=='__main__':unittest.main()
