import unittest
from g171_demo import *

class G171(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=demo(quick=True)
    def test_original(self):self.assertEqual(self.z['exclusions']['original']['closed_negative'],12)
    def test_missing_wire(self):
        x=next(x for x in load('g171_results.json')['original'] if x['label']=='active:18' and x['K']==4)
        self.assertEqual(x['root_conflict'],dict(signature=['edge',[['gamma',2],['gamma',2]]],target=1,lower=0,upper=0))
    def test_alternative(self):self.assertEqual(self.z['exclusions']['alternatives']['closed_negative'],36)
    def test_integrated(self):self.assertEqual(self.z['exclusions']['integrated']['closed_negative'],60)
    def test_audit(self):
        self.assertEqual(self.z['audit']['signature_matches'],4067);self.assertEqual(self.z['audit']['positive_controls'],33);self.assertEqual(self.z['recurrence_controls'],5);self.assertEqual(self.z['negative_controls'],12)
    def test_feasible_prefix(self):
        states,tr=phase_states();R=clone(states[9]);P,q,k=ledger_trace(R,tr[9:13]);C=Constraints(R,P,k);z=C.solve(R,P,k);self.assertTrue(z['witness']);m=z['witness']['mask'];s=0
        for i in bits(m):
            t=C.propagate(s,0,collections.Counter());self.assertIsNotNone(t);self.assertEqual(t[0]&~m,0);self.assertEqual(t[1]&m,0);s|=1<<i
        self.assertTrue(C.evaluate(m))
    def test_no_reproduction(self):self.assertFalse(self.z['exact_reproduction'])
if __name__=='__main__':unittest.main()
