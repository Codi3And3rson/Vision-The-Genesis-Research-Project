import unittest,json
from pathlib import Path
from g136_cores import components
from g136_interfaces import gate,cut,combine,wirelist
from g136_product import path_to_max
from g135_identity import clone,canon
from g123_routing import fixed_transducer
from g119_period import phase_graph
import networkx as nx

class G136(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=json.loads(Path('g136_cores.json').read_text())['rows'];cls.i=json.loads(Path('g136_interfaces.json').read_text());cls.p=json.loads(Path('g136_product.json').read_text())['rows']
    def test_cores(self):
        self.assertEqual([(x['minimum'],x['maximum']) for x in self.c],[(14,76),(14,80),(12,52),(14,74),(14,80)])
        self.assertEqual([x['removed'] for x in self.c],[0,0,8,0,0])
    def test_scc(self):
        for x in self.c:
            c=x['core'];g=phase_graph(fixed_transducer(clone(c['initial']),c['trace'],{int(a):b for a,b in c['mapping'].items()}));self.assertTrue(nx.is_strongly_connected(g))
    def test_projection_trials(self):
        self.assertEqual(sum(x['projection_checks'] for x in self.c),10240)
        self.assertTrue(all(x['active_component_counts']=={'1':2048} for x in self.c))
    def test_paths(self):
        for x in self.c:self.assertTrue(path_to_max(x))
    def test_fission_count(self):
        self.assertEqual(len(self.i['fission']),120)
        self.assertEqual(len({tuple(x['pair']) for x in self.i['fission']}),15)
    def test_fission_native(self):
        for x in self.i['fission']:
            u=clone(x['initial']);self.assertEqual(len(components(u)),1)
            for p in x['delayed_prefix']:u.rewrite(*p)
            u.rewrite(*x['gate']);self.assertEqual(len(components(u)),2)
            self.assertLessEqual(len(u.agents),x['product_maximum'])
    def test_product_extrema(self):
        for x in self.p:
            u=clone(x['initial']);u.rewrite(*x['gate']);self.assertEqual(len(u.agents),x['minimum'])
            for p in x['sequence']:u.rewrite(*p)
            self.assertEqual(len(u.agents),x['maximum'])
    def test_selector_native(self):
        for x in self.i['selectors']:
            a,b=x['variants'];self.assertEqual(a['initial']['wires'],b['initial']['wires']);self.assertNotEqual(a['recurrent_ceiling'],b['recurrent_ceiling'])
            for v in (a,b):
                u=clone(v['initial']);u.rewrite(*v['gate']);t=clone(v['output']);self.assertEqual((u.agents,u.wires),(t.agents,t.wires))
    def test_selector_trials(self):
        self.assertEqual(sum(len(v['trials']) for x in self.i['selectors'] for v in x['variants']),128)
        for x in self.i['selectors']:
            for v in x['variants']:
                for t in v['trials']:self.assertLessEqual(t['pre_peak'],v['root_upper_bound']);self.assertLessEqual(t['post_peak'],v['root_upper_bound']-2)
    def test_product_additivity(self):
        m={x['id']:x for x in self.c}
        for x in self.p:self.assertEqual(x['maximum'],sum(m[k]['maximum'] for k in x['pair']));self.assertEqual(x['root_upper_bound'],x['maximum']+2)
