import unittest
from g161_search import *
from g161_verify import local_audit,phase_certificate,physical
from g161_demo import demo
from g161_alternate import direct_search
class G161(unittest.TestCase):
    def test_local_defect(self):
        a,h=local_audit();z=load('g161_verify.json');self.assertEqual(a,z['local']);self.assertEqual(h,z['hist']);self.assertEqual(a['fixtures'],4545)
    def test_phase(self):
        z=phase_certificate();self.assertEqual(z,load('g161_verify.json')['phase']);self.assertEqual(z['phi'],17)
    def test_controls(self):
        z=demo();self.assertEqual(z['ledger_controls']['stats'],dict(construction_steps=1440,trials=72,continuation_steps=3072,roots=24));self.assertFalse(z['returning_constructor'])
    def test_projection_physical(self):
        d=clone(load('g136_cores.json')['rows'][2]['min_state']);tc=target_classes(d)
        for r in load('g161_verify.json')['cases'][:12]:
            q=clone(r['root']);w=tuple(map(tuple,r['mark']));c=tuple(r['classes']);a=physical(q,w,d,c,tc[c],1000);self.assertEqual(a,r['stats'])
            b=search(q,w,d,c,tc[c],1000)['stats'];self.assertEqual([a.get(k,0) for k in ('closures','ledger_18','ledger_22')],[b.get(k,0) for k in ('closures','ledger_18','ledger_22')])
    def test_search_accounting(self):
        z=load('g161_search.json');c=collections.Counter();
        for r in z['rows']:
            c.update(r['stats']);c.update(cases=1,complete=r['complete'],hits=len(r['hits']))
        self.assertEqual(dict(c),z['totals']);self.assertEqual(c['cases'],39004);self.assertEqual(c['complete'],38602);self.assertEqual(c['hits'],0)
    def test_alternative(self):
        z=load('g161_alternate.json');c=collections.Counter()
        for r in z['rows']:c.update(r['stats']);c.update(cases=1,complete=r['complete'],hits=len(r['hits']))
        self.assertEqual(dict(c),z['totals']);self.assertEqual(c['hits'],0)
    def test_direct_control(self):
        z=load('g161_controls.json')['rows'][0];r=clone(z['root']);d=clone(z['donor']);a=direct_search(r,d,cap=8);self.assertEqual(a['stats']['states'],8);self.assertFalse(a['complete'])
if __name__=='__main__':unittest.main()
