import unittest
from g186_demo import *
class TestG186(unittest.TestCase):
    def test_transducer(self):
        rows=read('g186_transducer.json')['rows'];self.assertEqual(len(rows),15);self.assertEqual(sum(replay(r) for r in rows),5728)
    def test_heredity(self):
        rows=read('g186_hereditary.json')['rows'];self.assertEqual(len(rows),4);self.assertEqual(sum(replay(r) for r in rows),8424)
    def test_extension_inventory(self):
        raw,rows=extensions();self.assertEqual((raw,len(rows)),(5776,2769))
    def test_extension_replay(self):self.assertEqual(audit_screen(),37041)
    def test_feedback(self):
        rows=read('g186_feedback.json')['rows'];self.assertEqual(len(rows),17);self.assertTrue(all(r['search']['status']=='closed' and not r['search']['hits'] and not r['search']['stats'].get('parent_plus_other') for r in rows));self.assertGreater(audit_feedback(),0)
    def test_feedback_negative_control(self):
        D,dr=payload((None,None),[(0,1)]);D.agents={a:'delta' for a in D.agents};w,rs,c=copy_net(D,dr,1,'min',0,'gamma');self.assertEqual(len(rs),2);self.assertEqual(len(components(w)),1)
if __name__=='__main__':unittest.main()
