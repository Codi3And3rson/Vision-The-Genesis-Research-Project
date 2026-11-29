import unittest
from g203_research import *
from g203_audit import packing,run as audit
from g203_shared import run as shared
class G203Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g203_evidence.json');cls.a=read('g203_audit.json')
    def test_motif_relabeling(self):
        for s in self.z['nodes'][:30]:
            u=ready(s);v=Universe(capacity=1000,fuel=1000);m={a:v.new_agent(u.agents[a]) for a in reversed(sorted(u.agents))}
            for a,b in edges(u):v.connect((m[a[0]],a[1]),(m[b[0]],b[1]))
            for r in range(3):
                self.assertEqual(hist(u,r),hist(v,r))
                for a in m:self.assertEqual(local(u,a,r),local(v,m[a],r))
    def test_packing(self):
        rng=random.Random(203002)
        for _ in range(120):
            sets=[set(rng.sample(range(12),rng.randint(1,4))) for _ in range(rng.randint(1,8))];p,_=packing(sets)
            best=max(len(c) for k in range(len(sets)+1) for c in combinations(range(len(sets)),k) if all(not sets[i]&sets[j] for i,j in combinations(c,2)))
            self.assertEqual(len(p),best)
    def test_growth_runs(self):
        z=self.z;self.assertEqual(len(z['growth']),40);self.assertEqual(sum(bool(r['runs']) for r in z['growth']),29)
        for r in z['growth']:
            for x in r['runs']:
                ss=r['snapshots'][x['round']-3:x['round']+1];self.assertEqual(x['counts'],[s['r2'].get(x['motif'],0) for s in ss]);self.assertTrue(all(a<b for a,b in zip(x['counts'],x['counts'][1:])))
    def test_matched_design(self):
        for i in range(len(self.z['selected'])):self.assertEqual(Counter(r['group'] for r in self.z['variants'] if r['source']==i),{'motif_preserved':3,'motif_changed':3})
    def test_replay(self):self.assertEqual(audit(),self.a)
    def test_graph_and_shared(self):
        z=self.z;self.assertEqual(graph_metrics(len(z['nodes']),z['edges']),z['final']);self.assertFalse(z['final']['productive_cycle_edges']);self.assertEqual(shared(),read('g203_shared.json'))
if __name__=='__main__':unittest.main()
