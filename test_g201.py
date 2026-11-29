import unittest
from g201_capacity import *

class G201Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=read('g201_evidence.json');cls.a=read('g201_audit.json');cls.c=read('g201_capacity.json')
    def test_inherited_graph(self):
        g=Graph();children,parents=inherited(g);self.assertEqual(len(children),53);self.assertEqual(len(parents),66);self.assertEqual(graph_metrics(len(g.nodes),g.edges),self.z['initial']);self.assertEqual(g.edges,self.z['edges'][:68])
    def test_replay(self):self.assertEqual(audit(self.z),self.a['stats'])
    def test_productive_paths(self):
        self.assertEqual(best_paths(self.z),self.a['paths']);self.assertEqual(len(self.a['compositions']),5)
        for p,c in zip(self.a['paths'],self.a['compositions']):
            self.assertEqual(compose(self.z,p['path']),c);self.assertEqual(sum(x['status'] in PERSIST for x in c['results']),2);self.assertFalse(c['restored'])
    def test_capacity(self):
        for b in self.c['terminals']:terminal_audit(b)
        for r in self.c['rows']:
            u=Universe.from_state(r['initial']);t=r['trace'];p=r['prefix_steps']
            for x in t[:p]:u.rewrite(*x)
            self.assertEqual(u.state(),r['boundary']);self.assertEqual(len(components(u)),r['capacity'])
            for x in t[p:]:u.rewrite(*x)
            self.assertEqual(u.state(),r['final']);self.assertEqual(canon(u),canon(ready(r['boundary'])))
        self.assertEqual(Counter(x['capacity'] for x in self.c['rows']),{2:2,3:3})
    def test_connector_controls(self):
        # Independent BFS without population-distance pruning, restricted to
        # connected prefixes. Compare every reachable target at depth four.
        targets=self.z['parents']+self.z['roots'];keys={canon(ready(self.z['nodes'][j])):j for j in targets}
        g=Graph()
        for s in self.z['nodes'][:119]:g.intern(ready(s))
        for root in self.z['roots'][::7]:
            s=self.z['nodes'][root];todo=deque([(s,0)]);seen={canon(ready(s))};hits=set()
            while todo:
                s,d=todo.popleft();u=Universe.from_state(s)
                if d==4:continue
                for p in u.active_pairs():
                    v=Universe.from_state(s);v.rewrite(*p)
                    if len(components(v))!=1:continue
                    k=canon(v)
                    if k in keys and keys[k]!=root:hits.add(keys[k])
                    if k not in seen:seen.add(k);todo.append((v.state(),d+1))
            r=connectors(g,root,targets,4,10000);self.assertEqual(r['status'],'closed');self.assertEqual(set(r['hits']),hits)
    def test_cycle_detection_logic(self):
        # Graph-theoretic synthetic control only, not a native reproducer.
        es=[dict(source=0,target=1,side=[dict(status='renewing')]),dict(source=1,target=0,side=[]),dict(source=2,target=2,side=[])]
        r=graph_metrics(3,es);self.assertEqual(r['productive_cycle_edges'],[0]);self.assertEqual(r['cyclic_sccs'],2)
        es.pop(1);self.assertEqual(graph_metrics(3,es)['productive_cycle_edges'],[])
if __name__=='__main__':unittest.main()
