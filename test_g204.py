import unittest
from g204_research import *

class G204(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g204_evidence.json');cls.a=read('g204_audit.json')
    def test_extract_ports(self):
        for r in self.z['rows']:
            u=Universe.from_state(r['source']);v,m,b=extract(u,r['root']);self.assertEqual(v.state(),r['passive'][0]['initial']);self.assertEqual(set(m),ball(u,r['root'],2));check_projection(v,u,m,b)
    def test_passive_modes(self):
        for r in self.z['rows']:
            p=r['passive'];self.assertEqual(p[0]['trace'],p[1]['trace']);self.assertEqual(p[0]['trace'],p[2]['trace']);self.assertEqual(len({repr(projection(Universe.from_state(x['final']),x['anchors'])) for x in p}),1)
    def test_native_context_reexecution(self):
        for r in self.z['rows'][::5]:
            for p in r['passive']:self.assertEqual(transfer(r['source'],r['root'],p['mode']),p)
            self.assertEqual(active_context(r['source'],r['root']),r['active'])
    def test_inert_anchors(self):
        for r in self.z['rows']:
            for p in r['passive']:
                u=Universe.from_state(p['final']);self.assertTrue(all(u.wires[(a,0)]==(a,2) for a in p['anchors']));self.assertFalse(u.active_pairs())
    def test_replication(self):
        for r in self.z['replication']:
            c=r['construction'];u=Universe.from_state(c['machine_final']);o=Universe.from_state(c['original']);self.assertEqual(len(c['machines']),2)
            for ids in c['machines']:self.assertTrue(verify_mapping(o,component(u,set(ids)),dict(zip(canonical_order(o),ids))))
            for p in r['operation_trace']:u.rewrite(*p)
            self.assertEqual(u.state(),r['final']);self.assertEqual(set(u.agents),set(sum((x['ids'] for x in r['outputs']),[])))
    def test_audit_counts(self):
        a=self.a['stats'];self.assertEqual(a['passive_contexts'],3*len(self.z['rows']));self.assertEqual(a['source_steps'],a['passive_steps']);self.assertEqual(a['reverse_steps'],a['passive_steps']);self.assertEqual(a['replication_trials'],4)
if __name__=='__main__':unittest.main()
