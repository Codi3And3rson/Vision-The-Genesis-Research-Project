import unittest
from g189_research import *
from g189_synthesis import search,bridge_targets
from g189_waste import search_waste,controls
class G189(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=read('g189_branches.json');cls.a=read('g189_synthesis.json');cls.b=read('g189_waste.json');cls.D=Universe.from_state(cls.a['target'])
    def test_accounting(self):
        z=self.z;self.assertEqual(len(z['roots']),754);self.assertEqual(z['seed_count'],606);self.assertEqual(len(z['nodes']),1358);self.assertEqual(sum(n['status']!='node_cap' for n in z['nodes']),1200);self.assertEqual(sum(len(n.get('trace',[])) for n in z['nodes']),56938)
    def test_segment(self):
        for i in (0,3,100,599,603,762,1199):
            n=self.z['nodes'][i];r=segment(n['initial']);self.assertEqual(r,{k:n[k] for k in r})
    def test_graph_bounds(self):
        z=self.z;self.assertEqual(classify_graph(z),z['classification']);b=z['classification']['bounds'];self.assertTrue(all(any(b[j]==[0,0] for j in n['children']) for n in z['nodes'] if n['status']=='split'));self.assertFalse(z['classification']['split_cycle_nodes'])
    def test_bridge(self):
        for r in self.a['rows'][::8]:self.assertEqual(search(Universe.from_state(r['initial']),self.D,r['depth'],r['cap']),{k:v for k,v in r.items() if k!='index'})
    def test_waste(self):
        for r in self.b['rows'][::12]:self.assertEqual(search_waste(Universe.from_state(r['initial']),self.D,r['depth'],r['cap']),{k:v for k,v in r.items() if k!='index'})
    def test_controls(self):self.assertEqual(controls(),self.b['controls'])
if __name__=='__main__':unittest.main()
