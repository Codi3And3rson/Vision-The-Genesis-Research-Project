import unittest,hashlib,json
from pathlib import Path
from g114_cuts import survey,cuts,weight,trap,predict,obstruction,subsets
from g114_return import experiment,correspondence,signature,clone,Universe,canon,passive
from g114_controls import experiment as controls
import test_g113

def plain(x):return json.loads(json.dumps(x))
class G114(unittest.TestCase):
    def test_kernel(self):test_g113.G113('test_kernel').test_kernel()
    def test_cuts(self):self.assertEqual(plain(survey()),json.loads(Path('g114_cuts.json').read_text()))
    def test_returns(self):self.assertEqual(plain(experiment()),json.loads(Path('g114_return.json').read_text()))
    def test_controls(self):self.assertEqual(plain(controls()),json.loads(Path('g114_controls.json').read_text()))
    def test_large_cut(self):
        for h in (False,True):
            u,ps=trap(512,h);m,cert,c=cuts(u);self.assertEqual(m,[frozenset(ps)]);self.assertEqual(weight(cert,ps),1)
            for p in (ps[0],ps[len(ps)//2],ps[-1]):self.assertEqual(weight(cert,[q for q in ps if q!=p]),0)
    def test_mapping_disconnected(self):
        a=Universe(capacity=8192,fuel=1000000);b=Universe(capacity=8192,fuel=1000000)
        for u in (a,b):
            for t in ('gamma','gamma','delta','delta','gamma','gamma'):u.new_agent(t)
        for x,y in ((1,2),(3,4),(5,6)):a.connect((x,0),(y,0))
        for x,y in ((1,5),(3,4),(2,6)):b.connect((x,0),(y,0))
        self.assertIsNotNone(correspondence(a,b));b.connect((1,1),(2,1));self.assertIsNone(correspondence(a,b))
    def test_g113_examples(self):test_g113.G113('test_minimal_examples').test_minimal_examples()
    def test_g113_rank(self):test_g113.G113('test_rank').test_rank()
    def test_g112_traps(self):test_g113.G113('test_g112_traps').test_g112_traps()
    def test_g093(self):test_g113.G113('test_g093').test_g093()
    def test_g086(self):test_g113.G113('test_g086').test_g086()
if __name__=='__main__':unittest.main()
