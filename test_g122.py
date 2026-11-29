import unittest,hashlib
from g122_near import *
from g122_scaffold import compare,strip
import networkx as nx

def plain(x):return json.loads(json.dumps(x))
class G122(unittest.TestCase):
    def test_kernel(self):
        self.assertEqual(hashlib.sha256(__import__('pathlib').Path('genesis_kernel.py').read_bytes()).hexdigest(),'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_template_equivalence(self):
        for r in read('g121_slots.json')['rows']:
            o=tuple(r['order']);g=r['g'];d=r['d'];self.assertEqual(lifetime(o,g,d),template(o,g,d))
            for slot in product(('d','g'),range(4)):
                self.assertEqual(lifetime(o,g,d,{slot:1}),template(o,g,d,(slot,)))
    def test_lifetime_coverage_and_sample(self):
        r=read('g122_lifetimes.json');self.assertEqual(len(r['rows']),408);s=Solver()
        for i,(a,b) in enumerate(zip(specs(),r['rows'])):
            self.assertEqual(plain(a),{k:b[k] for k in a});self.assertEqual(b['status'],'unsat');st,ev,m=build(a);self.assertEqual([len(x) for x in st],b['population'])
            if i%9==0:self.assertEqual(s.run(*encode(st,ev,m,True),timeout=5000)[0],'unsat')
    def test_lineages(self):
        r=read('g122_lineage.json');self.assertEqual(len(r['rows']),69);cs=list(originals());s=Solver()
        for a in r['rows']:
            z=extract(repeat_cert(cs[a['index']],a['multiplier']));self.assertEqual(plain(z),{k:a[k] for k in z});self.assertEqual(z['permanent'],[])
            u=clone(z['initial']);t=transducer(u,z['trace']);self.assertEqual(exact(phase_graph(t),t['weights'])['gain'],4*a['multiplier'])
            if a['index']<3 or a['multiplier']==1:
                st,ev,m=build(z['spec']);self.assertEqual(s.run(*encode(st,ev,m,False,pin=u),timeout=5000)[0],'sat');self.assertEqual(s.run(*encode(st,ev,m,True,pin=u),timeout=5000)[0],'unsat')
    def test_neighborhood(self):
        r=read('g122_near.json');self.assertEqual(len(r['rows']),257);s=Solver()
        for i,(a,b) in enumerate(zip(near_specs(),r['rows'])):
            self.assertEqual(plain(a),{k:b[k] for k in a});self.assertEqual(b['status'],'unsat');st,ev,m=build(a)
            if i%11==0:self.assertEqual(s.run(*encode(st,ev,m,True),timeout=5000)[0],'unsat')
            if b.get('unrestricted')=='sat':
                c=b['unrestricted_witness'];u=clone(c['initial']);self.assertEqual(s.run(*encode(st,ev,m,False,pin=u),timeout=5000)[0],'sat');self.assertEqual(repeat_fixed(c,16),c['replay']);t=transducer(u,c['trace']);self.assertEqual(exact(phase_graph(t),t['weights'])['gain'],4);self.assertTrue(mixed_cycle(u));extract(c)
    def test_scaffold_projection(self):
        r=read('g122_scaffold.json');self.assertEqual(len(r['rows']),126);active=0
        for a in r['rows']:
            c=a['certificate'];z=strip(c);self.assertEqual(plain(z),a['reduced']);u=clone(c['initial']);p=set(z['removed']);active+=not bool(p&passive(u)[0]);self.assertEqual(plain(compare(c,limit=24,bound=max(12,len(u.agents)+6) if a['kind']=='inert' else 14)),a['comparison']);extract(c)
        self.assertEqual(active,8)
    def test_permuted_permanent_scaffold(self):
        r=next(a for a in read('g122_scaffold.json')['rows'] if a['kind']=='inert' and len(a['reduced']['removed'])==3);c=r['certificate'];x,y,z=r['reduced']['removed'];c['mapping'][str(x)]=z;c['mapping'][str(z)]=x;self.assertEqual(set(strip(c)['removed']),{x,y,z});self.assertEqual(set(extract(c)['permanent']),{x,y,z})
    def test_scaffold_stress(self):
        from g122_scaffold_stress import experiment
        self.assertEqual(plain(experiment()),read('g122_scaffold_stress.json'))
    def test_unique_witnesses(self):
        old={canon(clone(c['initial'])) for c in originals()};new=set()
        for r in read('g122_near.json')['rows']:
            if r.get('unrestricted')!='sat':continue
            u=clone(r['unrestricted_witness']['initial']);g=nx.Graph();g.add_nodes_from(u.agents);g.add_edges_from((a[0],b[0]) for a,b in u.wires.items());self.assertTrue(nx.is_connected(g));new.add(canon(u))
        self.assertEqual(len(new),37);self.assertEqual(len(new-old),34)
if __name__=='__main__':unittest.main()
