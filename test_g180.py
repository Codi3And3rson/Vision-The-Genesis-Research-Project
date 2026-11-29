import unittest
from g180_research import *
from g180_demo import demo
class G180(unittest.TestCase):
    def test_roundtrip(self):
        for r in read('g174_daughters.json')['rows']:
            u=Universe.from_state(r['root']);v,a=quote(u);self.assertEqual(len(v.agents),5*len(u.agents)+1);self.assertIsNotNone(mapping(u,decode(v,a)))
    def test_copy_replay(self):
        d=demo();self.assertEqual(d['replay']['decoded_copies'],84);self.assertFalse(d['native_decoder'])
    def test_interface(self):
        self.assertEqual(norm(interface_audit()),read('g180_results.json')['interface'])
    def test_dual(self):
        self.assertEqual(norm(dual()),read('g180_results.json')['dual'])
    def test_invalid_quote(self):
        u=Universe();a=u.new_agent('delta')
        with self.assertRaises(AssertionError):quote(u)
    def test_no_free_port_creation(self):
        u=Universe();a=u.new_agent('delta');b=u.new_agent('gamma');u.connect((a,0),(b,0));before=len(free(u));u.rewrite(a,b);self.assertEqual(len(free(u)),before);self.assertEqual(len(rooted(u,min(u.agents))[1]),4)
if __name__=='__main__':unittest.main()
