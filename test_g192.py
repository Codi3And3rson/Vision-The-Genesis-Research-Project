import unittest
from g192_research import *
from g192_audit import audit,ledger_table,RULE_VECTORS
class TestG192(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=read('g192_evidence.json')
    def test_banks(self):
        for r,rs in zip(self.z['daughter_banks'],self.z['daughter_repairs']):
            self.assertEqual(r['size'],r['base']+len(rs));self.assertEqual(r['waste_new'],sum(x['waste'] for x in rs));self.assertGreater(r['waste_new'],0)
    def test_replay(self):self.assertEqual(audit(self.z),read('g192_audit.json'))
    def test_selection(self):
        probes,selected=candidates();self.assertEqual(probes,self.z['probes']);self.assertEqual([x['label'] for x in selected],[x['label'] for x in self.z['rows']]);self.assertEqual(len({canon(ready(x['final'])) for x in selected}),len(selected))
    def test_adaptive(self):
        for r in self.z['rows']:
            self.assertEqual(len(r['tiers']),1+int(r['tiers'][0]['status']=='capped'))
            for t in r['tiers']:
                self.assertLessEqual(t['states'],t['cap']);self.assertEqual(t['status']=='capped',bool(t['stats'].get('omitted') or t['stats'].get('fallback_capped')))
    def test_ledger(self):
        t=ledger_table(8);self.assertEqual(t[(0,0,0)],0)
        for v in RULE_VECTORS:self.assertEqual(t[v],1)
        self.assertEqual(t[(0,0,2)],3);self.assertEqual(t[(2,2,0)],2)
        for v,d in t.items():self.assertGreaterEqual(d,abs(sum(v))//2)
    def test_controls(self):
        self.assertEqual(len(self.z['controls']),4)
        for r in self.z['controls']:
            self.assertTrue(all(x>=3 for x in r['repair']));self.assertEqual(r['construction'],1+sum(r['repair']));self.assertEqual(len(r['outputs']),2)
if __name__=='__main__':unittest.main()
