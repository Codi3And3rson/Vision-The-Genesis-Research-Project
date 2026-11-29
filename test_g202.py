import unittest
from g202_audit import run as audit_run
from g202_controls import run as control_run
from g202_research import *
class G202Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g202_evidence.json');cls.a=read('g202_audit.json');cls.c=read('g202_controls.json')
    def test_preserved_graph(self):
        z=read('g201_evidence.json');self.assertEqual(self.z['nodes'][:210],z['nodes']);self.assertEqual(self.z['edges'][:204],z['edges']);self.assertEqual(self.z['certs'][:57],z['certs'])
    def test_capacity_propagation(self):
        g,z=load_graph();self.assertEqual({str(i):p for i,p in capacities(g,[]).items()},self.z['initial_capacity']);g.nodes=self.z['nodes'];g.edges=self.z['edges'];g.certs=self.z['certs'];g.index={canon(ready(s)):i for i,s in enumerate(g.nodes)}
        self.assertEqual(json.loads(json.dumps(capacities(g,self.z['normalized']))),self.z['capacity'])
    def test_full_replay(self):self.assertEqual(audit_run(),self.a)
    def test_connector_controls(self):self.assertEqual(json.loads(json.dumps(control_run())),self.c)
    def test_capacity_selection(self):
        z=self.z;old=read('g201_evidence.json');capped={r['root'] for r in old['connectors'] if r['status']=='capped'};skip=set(z['skipped']);attempt={r['root'] for r in z['connectors']};self.assertEqual(capped,skip|attempt);self.assertFalse(skip&attempt);self.assertTrue(all(str(i) in z['mid_capacity'] for i in skip));self.assertTrue(all(r['status']=='capped' for r in z['connectors']))
    def test_graph(self):self.assertEqual(graph_metrics(len(self.z['nodes']),self.z['edges']),self.z['final']);self.assertEqual(self.z['final']['productive_cycle_edges'],[])
if __name__=='__main__':unittest.main()
