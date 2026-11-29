import json,unittest
from collections import Counter
from g085_mixed import ROOT,world,audit,ROLES,KINDS,BIRTH,EVENTS,loop,receipt_shape
from g085_experiment import replay,screen
from genesis_kernel import Universe
D=json.loads((ROOT/'g085_results.json').read_text())
class TestG085(unittest.TestCase):
    def test_all_baselines(self):
        for a in D['baseline']:
            n=a['n'];u,m=world(n);self.assertEqual(u.active_pairs(),[(m['ids']['core'],m['stages'][0]['t'])]);b=audit(n,trace=False);self.assertEqual(b['counts'],{'strict':9600**n});self.assertEqual(b['states'],a['states']);self.assertEqual(b['peak'],a['peak'])
    def test_literal_one_stage(self):
        a=audit(1,literal=True,limit=400000,trace=False);self.assertEqual(a['counts'],{'strict':9600})
    def test_trace_replay(self):
        for a in D['baseline']:
            p=replay(a);self.assertEqual(p['initial']+p['births']-p['consumed'],p['final']);self.assertEqual(p['rewrites'],27*a['n']);self.assertEqual(len(p['received']),2*a['n']);self.assertEqual(len(p['receipts']),a['n']);self.assertEqual(p['final'],5+2*a['n'])
    def test_controls(self):
        for k,a in D['controls'].items():
            b=audit(2,control=k,limit=4000,trace=False);self.assertEqual(b['counts'],a['counts']);self.assertFalse(b['counts'].get('strict'));self.assertFalse(any('bound' in k for k in b['counts']))
    def test_cuts(self):
        neutral=[]
        for a in D['cuts']:
            b=audit(2,cut=a['cut'],limit=4000,trace=False);self.assertEqual(b['counts'],a['counts']);self.assertFalse(any('bound' in k for k in b['counts']))
            if b['counts'].get('strict'):neutral.append(a['cut'])
        self.assertEqual(neutral,[52])
    def test_economy_screen(self):
        rows=screen();self.assertEqual(json.loads(json.dumps(rows)),D['screen']);self.assertEqual(len(rows),1034);self.assertFalse(any(a['counts'].get('strict') for a in rows))
if __name__=='__main__':unittest.main()
