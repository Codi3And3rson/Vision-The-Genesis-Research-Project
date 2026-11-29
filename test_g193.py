import unittest
from g193_audit import *
class TestG193(unittest.TestCase):
    def test_inventory_extinction(self):
        self.assertEqual(bound((4,0,0),(2,2,0),'inventory',10),INF)
        self.assertLess(bound((4,0,0),(2,2,0),'ledger',10),INF)
    def test_split_requirement(self):
        self.assertEqual(bound((2,2,0),(4,4,0),'ledger',10),2)
        self.assertEqual(bound((2,2,0),(4,4,0),'ledger',10,True),6)
    def test_reverse(self):
        for a in ((2,2,0),(2,2,2),(0,0,2)):
            for (b,f),n in forward(a,4).items():
                self.assertLessEqual(bound(a,b,'inventory',4,f),n)
    def test_audit(self):
        self.assertEqual(json.loads(json.dumps(audit(read('g193_evidence.json')))),read('g193_audit.json'))
    def test_match(self):
        z=read('g193_evidence.json');self.assertEqual(z['bank_sizes'],[1987,1987])
        for r in z['rows']:
            for t in r['tiers']:
                self.assertEqual([x['mode'] for x in t],['population','ledger','inventory'])
                self.assertEqual(len({(x['depth'],x['cap'],x['branchcap']) for x in t}),1)
    def test_controls(self):
        z=read('g193_evidence.json');self.assertEqual(len(z['controls']),4)
        for r in z['controls']:self.assertTrue(all(x['status']=='hit' for x in r['results']))
if __name__=='__main__':unittest.main()
