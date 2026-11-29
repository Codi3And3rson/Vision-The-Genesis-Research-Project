import unittest
from g166_demo import *
class TestG166(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=demo()
    def test_rounds(self):
        r=self.d['waves'];self.assertEqual((r['roots'],r['rounds'],r['events']),(63,839,13755))
    def test_global_exclusions(self):self.assertEqual(self.d['waves']['global_exclusions'],17)
    def test_extended(self):
        r=self.d['extended'];self.assertEqual(r['final_components'],[24,264]);self.assertEqual(r['excluded_emission_lengths_at_most'],60);self.assertEqual([17+4*k for k in range(11)][-1],57)
    def test_embedding(self):
        r=self.d['embedding'];self.assertEqual((r['cases'],r['events'],r['residual']),(35,801,417))
    def test_lineages(self):
        r=self.d['lineage'];self.assertEqual((r['cases'],r['turnover'],r['daughter_range']),(26,26,[16,28]))
    def test_prefix_exact(self):
        r=load('g166_prefix.json')['rows'][0];z=load('g164_controls.json')['rows'][r['index']];P=clone(z['root']);D=sub(clone(z['final']),set(z['daughter_ids']));reg={};a,s=product_prefix(P,D,r['K'],r['depth'],registry=reg);b,t=product_prefix(P,D,r['K'],r['depth'],True,reg);self.assertEqual(a,b);self.assertEqual((s,t,len(a)),(r['raw'],r['reduced'],r['endpoints']))
    def test_caps(self):
        r=self.d['waves'];self.assertEqual(r['stops']['population_cap'],36);self.assertEqual(r['stops']['round_limit'],10);self.assertFalse(self.d['exact_returning_constructor'])
if __name__=='__main__':unittest.main()
