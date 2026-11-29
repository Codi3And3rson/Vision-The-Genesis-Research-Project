import json, unittest
from g087_refine import *
from g086_experiment import replay
D=json.loads((ROOT/'g087_results.json').read_text());E=json.loads((ROOT/'g087_extended.json').read_text());F=json.loads((ROOT/'g087_refined.json').read_text())
class TestG087(unittest.TestCase):
    def test_calibration(self):
        for coop in (False,True):self.assertEqual(audit(BASE,cooperative=coop)['counts'],{'strict':33440})
        for a in E['baseline']:
            n=a['n'];b=old_audit(n,trace=False);self.assertEqual(b['counts'],{'strict':33440**n});self.assertEqual(b['states'],a['states'])
    def test_stratified_reduction_reproduction(self):
        from itertools import zip_longest
        count=0;checked=0
        for candidate,row,other in zip_longest(candidates(),D['rows'],E['cooperative']['rows']):
            self.assertIsNotNone(candidate);self.assertIsNotNone(row);self.assertIsNotNone(other)
            k,e,d,f=candidate
            for r in (row,other):
                self.assertEqual(k,{int(a):t for a,t in r['kinds'].items()});self.assertEqual(e,norm(r['edges']))
            if count%137==0 or row['status']=='inconclusive' or row['best']>=4 or other['best']>=4:
                for coop,r in ((False,row),(True,other)):
                    a=audit(build(k,e),limit=400,stop=True,cooperative=coop);self.assertEqual(a['counts'],r['counts']);self.assertEqual(a['states'],r['states'])
                checked+=1
            count+=1
        self.assertEqual(count,13260);print('Reduction layouts reproduced:',count,'stratified audits per contract:',checked)
    def test_refinements(self):
        from itertools import zip_longest
        count=0;checked=0
        for candidate,row in zip_longest(candidates_refined(),F['rows']):
            self.assertIsNotNone(candidate);self.assertIsNotNone(row);k,e,f=candidate
            self.assertEqual(e,norm(row['edges']));self.assertEqual(k,{int(a):t for a,t in row['kinds'].items()})
            if count%101==0 or row['status']=='inconclusive' or row['best']>=4:
                a=audit(build(k,e),limit=400,stop=True,cooperative=True);self.assertEqual(a['counts'],row['counts']);checked+=1
            count+=1
        self.assertEqual(count,4551);print('Refinement layouts reproduced:',count,'stratified audits:',checked)
    def test_gate_literal(self):
        for a in gate_contractions():
            self.assertEqual(a['counts'],{'strict':1520,'unsafe':68});self.assertEqual(audit(Universe.from_state(a['initial']),literal=True,limit=100000)['counts'],a['counts'])
    def test_postponement(self):
        for a in gate_contractions():
            p=postpone(a);self.assertEqual(len(p['trace']),7);self.assertEqual(set(p['children']),{p['cleanup'][0]+2,p['cleanup'][0]+3});u=Universe.from_state(a['initial'])
            for s in p['trace']:self.assertEqual(native_step(u,tuple(s['pair'])),s)
            self.assertEqual(u.state(),p['state']);self.assertIn(p['enabled'],u.active_pairs());self.assertIn(p['cleanup'],u.active_pairs());self.assertFalse(loop(u,p['carrier'],'gamma'))
    def test_resource_and_receipt(self):
        n=16;r=replay(E['baseline'][-1]);self.assertEqual((r['initial'],r['births'],r['consumed'],r['final'],r['rewrites']),(293,576,832,37,416));self.assertEqual(len(r['receipts']),n);self.assertEqual(len(r['received']),2*n)
if __name__=='__main__':unittest.main()
