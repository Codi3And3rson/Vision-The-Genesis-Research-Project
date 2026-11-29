import unittest,json
from pathlib import Path
from g115_polynomial import survey,Solver
from g115_species import survey as species,Species,color
from g115_period import experiment as period,correspondence,clone,passive,free,closure
from g115_fresh import experiment as fresh
from g114_cuts import trap,cuts,weight
from g110_weighted import simple_growth
from g114_return import signature
import test_g114

def plain(x):return json.loads(json.dumps(x))
def read(name):return json.loads(Path(name).read_text())
class G115(unittest.TestCase):
    def test_kernel(self):test_g114.G114('test_kernel').test_kernel()
    def test_polynomial(self):self.assertEqual(plain(survey()),read('g115_polynomial.json'))
    def test_species(self):self.assertEqual(plain(species()),read('g115_species.json'))
    def test_period(self):self.assertEqual(plain(period()),read('g115_period.json'))
    def test_fresh(self):self.assertEqual(plain(fresh()),read('g115_fresh.json'))
    def test_large_counts(self):
        for h in (False,True):
            u,ps=trap(512,h);s=Solver(u);self.assertEqual(sum(s.solve().values()),2**len(ps)-1)
    def test_excursion_replay(self):
        for name in ('g115_period.json','g115_fresh.json'):
            for e in read(name)['examples']:
                u=clone(e['edges'][0]['initial']);pop=[len(u.agents)];cnt=[0,0,0];f=free(u)
                for edge in e['edges']:
                    v=clone(edge['initial']);m=correspondence(v,u);self.assertIsNotNone(m);p=tuple(m[x] for x in edge['pair']);cnt[color(u,p)]+=1;u.rewrite(*p);self.assertFalse(passive(u)[0]);self.assertEqual(free(u),f);self.assertIsNotNone(correspondence(u,clone(edge['terminal'])));pop.append(len(u.agents))
                self.assertEqual(pop,e['populations']);self.assertEqual(pop[0],pop[-1]);self.assertGreaterEqual(max(abs(p-pop[0]) for p in pop),4);self.assertEqual(cnt[0],cnt[1]+cnt[2])
    def test_species_examples(self):
        for e in read('g115_species.json')['examples']:
            u=clone(e['initial']);v=clone(u);m,g,d=e['counts'];self.assertEqual(m,2*g);self.assertEqual(m,2*d)
            for p in e['batch']:v.rewrite(*p);self.assertFalse(passive(v)[0])
            self.assertIsNotNone(correspondence(v,clone(e['terminal'])))
    def test_growth_control(self):
        g=simple_growth();u=clone(g['initial']);r=closure(u,6,16);self.assertEqual(r['status'],'complete_window');self.assertEqual(r['stats']['shed_excluded'],1)
    def test_g114_cuts(self):test_g114.G114('test_large_cut').test_large_cut()
    def test_g114_mapping(self):test_g114.G114('test_mapping_disconnected').test_mapping_disconnected()
    def test_g113_rank(self):test_g114.G114('test_g113_rank').test_g113_rank()
    def test_g093(self):test_g114.G114('test_g093').test_g093()
    def test_g086(self):test_g114.G114('test_g086').test_g086()
if __name__=='__main__':unittest.main()
