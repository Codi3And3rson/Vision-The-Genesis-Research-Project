import unittest
from g162_demo import *
class G162(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=load('g162_phase.json');cls.c=load('g162_controls.json');cls.s=load('g162_multicut.json');cls.n=load('g162_neighborhood.json');cls.d=clone(cls.p['witness']['state'])
    def test_phase(self):
        p=self.p;self.assertEqual(p['states'],p['stats']['expanded']+p['frontier']);self.assertEqual(p['stats']['edges'],p['stats']['known_edges']+p['states']-1+p['stats'].get('omitted_edges',0));self.assertFalse(p['complete']);self.assertEqual(p['witness']['phi'],17)
        r=load('g136_cores.json')['rows'][2];v=clone(r['min_state']);v.capacity=10000;v.fuel=1000000
        for pair in p['witness']['trace']:v.rewrite(*pair)
        self.assertEqual(v.state(),p['witness']['state']);self.assertEqual(canon(v),canon(clone(load('g161_phase.json')['min_witness']['state'])))
    def test_ledger(self):
        self.assertEqual(ledger(self.d,0),(12,1,4,0));self.assertEqual(ledger(self.d,1),(14,2,5,1));self.assertEqual(inactive(self.d),8)
    def test_replay(self):
        self.assertEqual(demo()['controls'],self.c['totals']);self.assertFalse(demo()['returning_constructor'])
    def test_cut_bounds(self):
        for r in self.c['rows']+self.s['rows']:
            p=clone(r['root']);d=clone(r['donor']);missing=[e for e in wires(d) if p.wires[e[0]]!=e[1]];self.assertEqual(len(missing),r['cuts']);self.assertEqual(sum(cls(d,x)!=cls(d,y) for x,y in missing),r['cross']);self.assertEqual(len(components(p)),1)
    def test_search_accounting(self):
        for source in (self.s,self.n):
            total=collections.Counter()
            for r in source['rows']:
                total.update(r['stats']);total.update(cases=1,complete=int(r['complete']));self.assertEqual(r['complete'],not r['stats'].get('capped_branches',0));self.assertLessEqual(r['stats']['states'],source['cap']);self.assertFalse(r['hits'])
            for key,value in total.items():self.assertEqual(source['totals'][key],value)
    def test_saturation(self):
        for r,proof in zip(self.c['rows'],self.n['saturation']):
            self.assertEqual(saturation(r),proof)
            for x in proof:self.assertGreaterEqual(x['parent_inactive'],x['daughter_inactive']);self.assertEqual(x['remainder_inactive'],0)
    def test_known_route_search(self):
        for r in self.n['rows']:self.assertGreater(r['stats'].get('closed_17',0)+r['stats'].get('closed_21',0),0)
    def test_cap_replay(self):
        r=self.s['rows'][0];self.assertEqual(protected_search(clone(r['root']),clone(r['donor']),self.s['cap']),{k:r[k] for k in ('stats','complete','hits','examples')})
if __name__=='__main__':unittest.main()
