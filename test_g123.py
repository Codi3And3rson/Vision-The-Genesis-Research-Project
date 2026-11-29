import unittest,hashlib
from g123_experiment import *
from g123_flow import wire_flow,experiment as flow_experiment
from g123_replay import experiment as replay_experiment
from pathlib import Path

def plain(x):return json.loads(json.dumps(x))
class G123(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_search_coverage(self):
        r=read('g123_search.json');self.assertEqual(len(r['rows']),154);self.assertEqual(Counter(len(x['spec']['order']) for x in r['rows']),{8:77,12:77});self.assertEqual([plain(x) for x in specs()],[{k:r[k] for k in ('spec','group')} for r in r['rows']])
        for i,a in enumerate(r['rows']):
            st,ev,m=build(a['spec']);self.assertEqual([len(x) for x in st],a['balanced']['population']);self.assertEqual(a['balanced']['status'],'unsat')
            if i%13==0:self.assertEqual(query(a['spec'],'balanced',timeout=6000)['status'],'unsat')
    def test_weaker_return(self):
        rows=read('g123_search.json')['rows'];r=read('g123_return.json')['rows'];self.assertEqual([{k:a[k] for k in ('group','spec')} for a in r],[{k:a[k] for k in ('group','spec')} for a in rows if 'any_return' not in a]);self.assertEqual(len(r),68)
        for i,a in enumerate(rows):
            if 'any_return' in a:self.assertEqual(a['any_return']['status'],'unsat')
        for i,a in enumerate(r):
            self.assertEqual(a['result']['status'],'unsat')
            if i%9==0:self.assertEqual(query(a['spec'],'any_return',timeout=6000)['status'],'unsat')
    def test_symbolic_controls(self):
        rows=read('g123_controls.json')['rows'];data=read('g122_lineage.json')['rows'];self.assertEqual(len(rows),69)
        for i,(r,a) in enumerate(zip(rows,data)):
            st,ev,m=build(a['spec']);u=clone(a['initial']);t=fixed_transducer(u,a['trace'],m);g=phase_graph(t);T=len(ev);self.assertEqual(r['edges'],g.number_of_edges());self.assertEqual(r['existence'],'sat');self.assertEqual(r['mismatch'],'unsat')
            if i%8==0:
                s,names=encode(st,ev,m,False,pin=u);s+='\n'+add_provenance(st,ev,m);solver=Solver();self.assertEqual(solver.run(s,names,timeout=6000)[0],'sat')
                terms=[f'(not h0_{i}_{j})' if g.has_edge(i,j) else f'h0_{i}_{j}' for i in range(T) for j in range(T)]
                self.assertEqual(solver.run(s+'\n(assert '+OR(terms)+')',names,timeout=6000)[0],'unsat')
    def test_routing(self):self.assertEqual(plain(flow_experiment()),read('g123_flow.json'))
    def test_transport_cycle(self):
        # Abstract wire-routing fixture, not a native realization. Two cycle wires have no event exit.
        t=dict(wires=[0,1,2],weights=[2,-2],boundary=[[-2,0],[-1],[0]],parents=[[],[-3]])
        z=wire_flow(t);self.assertEqual(z['cycles'],1);self.assertEqual(z['cycle_wires'],2);self.assertEqual(z['phase_edges'],[(0,1)])
    def test_native_replays(self):self.assertEqual(plain(replay_experiment()),read('g123_replay.json'))
    def test_plain_witnesses(self):
        for a in read('g123_search.json')['rows']:
            if 'plain' not in a:continue
            c=a['plain']['witness'];self.assertEqual(a['plain']['status'],'sat');self.assertEqual(c['compensation']['gain'],len(a['spec']['order']));self.assertFalse(any(c['shedding']));self.assertTrue(all(c['mixed_cycles']))
            u=clone(c['initial']);st,ev,m=build(a['spec']);s,names=encode(st,ev,m,False,pin=u);self.assertEqual(Solver().run(s,names,timeout=4000)[0],'sat')
if __name__=='__main__':unittest.main()
