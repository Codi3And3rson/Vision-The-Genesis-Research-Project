import unittest,json,hashlib
from pathlib import Path
from g134_demo import load,validate_bound,reference,attain
from g134_verify import reduced
from g105_erasure import read,clone
from g131_shapes import shape
from g064_recurrence import canon
from g119_period import maximum_ideal,all_ideals
from g130_endpoints import audit
import networkx as nx

class G134(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=read('g134_realize.json')['rows'];cls.v=read('g134_verify.json');cls.s=load();cls.sol=read('g134_solver.json')['rows']
    def test_kernel_hash(self):self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_solver_status(self):self.assertEqual([sum(r['status']==s for r in self.sol) for s in ('sat','unsat','unknown')],[1,0,16]);self.assertEqual(sum(r['M']==8 for r in self.sol),13)
    def test_native_count(self):self.assertEqual(len(self.r),24);self.assertTrue(all(r['native_status']=='sat' and r['timing_status']==0 for r in self.r))
    def test_distinct_topology(self):self.assertEqual(len({canon(clone(r['witness']['initial'])) for r in self.r}),21)
    def test_timing(self):self.assertTrue(all(audit(r['spec'])['valid'] for r in self.r))
    def test_native_edges(self):
        for r in self.r:
            z=shape(r['spec']);self.assertEqual(set(map(tuple,z['edges'])),{(a,b) for a,b,d in r['phase_edges']});self.assertEqual((z['gain'],z['covered_creation'],z['covered_ann']),(0,8,8));self.assertTrue(reduced(r['spec'],z)['strong'])
    def test_fair_recurrence(self):
        for r in self.r:
            c=r['witness'];self.assertTrue(set(clone(c['initial']).active_pairs())<=set(map(tuple,c['trace'])));self.assertFalse(any(c['shedding']));self.assertFalse(any(c['mixed_cycles']));self.assertEqual(r['replay']['rewrites'],1024)
    def test_all_ideals(self):
        for r in self.r:
            g=nx.DiGraph();g.add_nodes_from(range(16));g.add_edges_from((a,b) for a,b,d in r['phase_edges']);w=[2 if k=='M' else -2 for k in r['order']];self.assertEqual(all_ideals(g,w),[(0,[]),(0,list(range(16)))]);self.assertEqual(maximum_ideal(g,w)[0],0)
    def test_primary_dual(self):self.assertEqual(validate_bound(self.s),62)
    def test_primary_attainment(self):e,peak=reference(self.s,8);self.assertEqual(peak,30);self.assertEqual(attain(self.s,e),76)
    def test_all_exact_peaks(self):
        self.assertEqual(len(self.v['rows']),24)
        for r,v in zip(self.r,self.v['rows']):self.assertEqual(r['initial']+r['bound']['extra'],v['attained_peak'])
    def test_event_identity(self):self.assertEqual(sum(v['stats']['frontier_comparisons'] for v in self.v['rows']),36864);self.assertEqual(sum(v['stats']['out_of_phase_order'] for v in self.v['rows']),425)
    def test_frontier(self):self.assertEqual(Path('g134_frontier.txt').read_text().strip(),'states 1445039 transitions 10326839 deadlocks 0 peak 76 normalized_returns 598032 max_spread 7')
    def test_native_closure_scope(self):z=read('g134_native_closure.json');self.assertEqual(z['status'],'node_budget');self.assertEqual(z['stats']['expanded'],1500);self.assertLessEqual(z['peak'],76)
    def test_compact_controls(self):self.assertEqual(self.v['stats']['endpoint_controls'],6683);self.assertEqual([p['strong'] for p in self.v['pins']],['sat','unsat'])
    def test_handshake_equations(self):
        # The zero-splice square is necessary, with exact port indices.
        rows=read('g133_components.json')['rows'];n=0
        for r in rows:
            s,z=r['spec'],r['result'];g,d=s['g'],s['d'];
            for j,l in z['lengths']:
                if j>=8 or l:continue
                a,i=divmod(g[j],2);b,k=divmod(d[j],2);self.assertEqual(g[b]%2,i);self.assertEqual(d[a],2*(g[b]//2)+k);n+=1
        self.assertEqual(n,40098)

if __name__=='__main__':unittest.main()
