import unittest,hashlib,json
from g120_native import *

def plain(x):return json.loads(json.dumps(x))
class G120(unittest.TestCase):
    def test_compensation_reproduce(self):
        from g120_compensation import experiment
        self.assertEqual(plain(experiment()),read('g120_compensation.json'))
    def test_native_reproduce(self):
        from g120_native import experiment
        self.assertEqual(plain(experiment()),read('g120_native.json'))
    def test_native_replay(self):
        stats=Counter()
        for i,r in enumerate(read('g120_native.json')['rows']):
            u=clone(r['initial']);z=r['path'];s=verify_trace(u,z['trace'],120900+i,orders=2,omissions=False);stats.update(s['stats']);v=clone(u)
            for p in z['trace']:v.rewrite(*p)
            self.assertEqual(v.agents,clone(z['terminal']).agents);self.assertEqual(v.wires,clone(z['terminal']).wires)
            if z['status']=='terminal':self.assertFalse(v.active_pairs())
            else:
                self.assertEqual(z['status'],'growth');self.assertTrue(mixed_cycle(v));n=len(v.agents)
                for p in z['growth_steps']:v.rewrite(*p)
                self.assertEqual(len(v.agents),n+16);self.assertTrue(mixed_cycle(v))
        print('Independent causal replay:',dict(stats),flush=True)
    def test_abstract_serial(self):
        g=nx.DiGraph();g.add_nodes_from(range(4));g.add_edges_from([(0,1,{'lag':0}),(1,2,{'lag':0}),(2,3,{'lag':0}),(3,0,{'lag':1})]);z=exact(g,[2,-2,2,-2]);self.assertEqual(z['extra'],2)
    def test_abstract_independent(self):
        g=nx.DiGraph();g.add_nodes_from(range(4));g.add_edges_from([(0,1,{'lag':0}),(2,3,{'lag':0})]);z=construct(g,[2,-2,2,-2]);self.assertEqual(z['deficit'],4);self.assertEqual(z['certificate']['extra'],4)
    def test_prefix_ideal(self):
        # Verify the optimizing counts as explicit finite event ideals of abstract lag grammars.
        rng=random.Random(120800);checked=0
        for n in (4,8,16):
            for k in range(50):
                g=nx.DiGraph();g.add_nodes_from(range(n));w=[2,-2]*(n//2)
                for a in g:
                    for b in g:
                        if a!=b and rng.random()<.4:g.add_edge(a,b,lag=rng.randrange(0 if a<b else 1,5))
                z=exact(g,w)
                if z['status']=='unbounded':continue
                c=z['counts'];events={(k,i) for i in range(n) for k in range(c[i])};done=set()
                for k,i in sorted(events):
                    req={(k-d['lag'],a) for a,_,d in g.in_edges(i,data=True) if k>=d['lag']};self.assertTrue(req<=done);done.add((k,i))
                self.assertEqual(sum(w[i] for _,i in done),z['extra']);checked+=1
        print('Abstract attained prefix ideals:',checked,flush=True);self.assertGreater(checked,0)
    def test_controls(self):
        z=read('g120_native.json');
        for r in z['quotients']:
            if r['full'] is not None:self.assertEqual(r['quotient']['peak'],r['full']['peak'])
        for r in z['windows']:
            g=nx.DiGraph();g.add_nodes_from(range(len(r['window']['nodes'])));g.add_edges_from((a,b) for a,b,*_ in r['window']['arcs']);self.assertTrue(nx.is_directed_acyclic_graph(g))
            for a,b,p,_ in r['window']['arcs']:
                v=clone(r['window']['nodes'][a]);v.rewrite(*p);self.assertFalse(passive(v)[0]);self.assertFalse(mixed_cycle(v));self.assertEqual(canon(v),canon(clone(r['window']['nodes'][b])))
    def test_kernel(self):self.assertEqual(hashlib.sha256(open('genesis_kernel.py','rb').read()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
if __name__=='__main__':unittest.main()
