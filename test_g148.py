import unittest,json,random
from pathlib import Path
from g148_cover import setup,canonical,comp,inv,sweep,symbolic,monodromy,clone
from g148_readout import order_for,path_for
from g147_cover import lift,wires
from g147_recur import orbits
from g134_demo import mapped
from g148_edges import check
class G148(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c={r['id']:r for r in json.loads(Path('g136_cores.json').read_text())['rows']};cls.a=json.loads(Path('g148_cover.json').read_text());cls.cert=json.loads(Path('g148_certify.json').read_text())['rows'];cls.edges=json.loads(Path('g148_edges.json').read_text())['rows'];cls.read=json.loads(Path('g148_readout.json').read_text());cls.orbit=json.loads(Path('g148_orbit_readout.json').read_text())['rows']
    def test_counts(self):
        self.assertEqual(len(self.a['rows']),15);self.assertEqual(len(self.a['representatives']),15);self.assertEqual(sum(r['stats'].get('resolved',0)+r['stats'].get('unresolved',0) for r in self.a['rows']),180)
    def test_native_transport(self):
        for r in self.a['representatives']:
            b,tr,m=setup(self.c[r['id']]['core']);d=r['degree'];x=tuple(map(tuple,r['voltage']));y=x
            for _ in range(r['period']):
                z,*_=sweep(b,tr,m,y,d);self.assertEqual(z,symbolic(b,tr,m,y,d)[0]);y=canonical(b,z,d)[0]
            self.assertEqual(x,y);self.assertEqual(monodromy(x,d),(r['group'],d,r['deck']))
    def test_gauge(self):
        rng=random.Random(48)
        for r in self.a['representatives']:
            b,tr,m=setup(self.c[r['id']]['core']);d=r['degree'];x=tuple(map(tuple,r['voltage']));g={a:tuple(rng.sample(range(d),d)) for a in b.agents};y=tuple(comp(inv(g[b]),comp(p,g[a])) for ((a,_),(b,_)),p in zip(wires(b),x));self.assertEqual(canonical(b,y,d)[0],x)
    def test_periods(self):
        for r in self.a['representatives']:
            w=r['witness'];u=clone(w['initial']);v=clone(u)
            for p in w['trace']:v.rewrite(*p)
            self.assertTrue(mapped(u,v,{int(a):b for a,b in w['mapping'].items()}))
    def test_bounds(self):
        self.assertEqual(len(self.cert),15)
        for r in self.cert:
            c=self.c[r['id']];self.assertEqual((r['minimum'],r['maximum']),(r['degree']*c['minimum'],r['degree']*c['maximum']));self.assertIsNotNone(r['turnover']);self.assertGreater(r['aggregate_checks'],0)
    def test_dependency_lifts(self):
        self.assertEqual(len(self.edges),15);self.assertTrue(all(r['scc']==1 for r in self.edges));self.assertTrue(all(r['matched_copy_dependencies']==r['degree']*r['matching_checks'] for r in self.edges))
    def test_readout(self):
        self.assertEqual(len(self.read['rows']),22);self.assertEqual(len(self.orbit),24)
        for r in self.read['rows']+self.orbit:
            b,tr,m=setup(self.c[r['parent']]['core']);u,lab=lift(b,r['voltage']);p=path_for(b,r['edge']);o,i=order_for(b,u,lab,r['edge'],p);self.assertEqual(i,r['bit']);self.assertEqual(i,(r['voltage']&r['mask']).bit_count()%2)
            v=clone(r['root'])
            for q in r['trace']:v.rewrite(*q);self.assertLessEqual(len(v.agents),r['bound'])
            out=clone(r['output']);self.assertEqual((v.agents,v.wires),(out.agents,out.wires))
    def test_fixed_and_varying(self):
        self.assertTrue(all(len({(x&r['mask']).bit_count()%2 for x in r['orbit']})==1 for r in self.read['rows']));self.assertTrue(any(r['signal_class']==[0,1] for r in self.orbit));self.assertTrue(any(len(r['orbit'])>1 and r['signal_class']==[0] for r in self.orbit))
if __name__=='__main__':unittest.main()
