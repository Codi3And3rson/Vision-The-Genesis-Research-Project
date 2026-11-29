import unittest
from g181_research import *
from g181_demo import demo
from g181_marker_search import evaluate
class TestG181(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=read('g181_results.json');cls.items=read('g174_daughters.json')['rows'];cls.marker=read('g181_marker_search.json')
    def test_typed(self):
        for it in self.items:
            u=Universe.from_state(it['root']);x=routing(u,'random',412,'typed',2);self.assertEqual(x['decode_steps'],2*(5*x['n']+x['d']+1))
    def test_uniform_flags(self):
        for it in self.items:
            u=Universe.from_state(it['root']);x=routing(u,'max',413,'flags');self.assertEqual(x['decode_steps'],5*x['n']+1)
        for mode in ('flags','typed'):
            u=Universe();a=u.new_agent('gamma');b=u.new_agent('delta');u.connect((a,0),(b,0));u.connect((a,1),(a,2));u.connect((b,1),(b,2));routing(u,'min',12,mode)
    def test_closed_relay(self):
        for p in ('min','max','random'):self.assertEqual(relay(45,4,12,p)['outputs'],4)
    def test_counts(self):
        d=self.data;self.assertEqual(len(d['rows']),180);self.assertEqual(d['stats']['typed_outputs'],96);self.assertEqual(d['stats']['species_flags'],936);self.assertEqual(d['relay']['outputs'],216)
    def test_marker_search(self):
        s=self.marker['stats'];self.assertEqual(s['exhaustive_descriptions'],3990);self.assertEqual(s['epsilon_gamma'],s['loop_gamma']);self.assertFalse(self.marker['examples']);self.assertEqual(sum(v for k,v in s.items() if k.startswith('epsilon_')),s['exhaustive_descriptions']+s['sampled_descriptions'])
    def test_replay(self):
        s=demo()['replay'];self.assertEqual(s['live_continuation_steps'],1536);self.assertEqual(s['live_branches'],12);self.assertEqual(s['routing_certificates'],12);self.assertEqual(s['relay_certificates'],18)
if __name__=='__main__':unittest.main()
