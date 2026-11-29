import unittest
from g170_demo import *

class G170(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.z=demo(regenerate_audits=False)
    def test_original(self):
        self.assertEqual(self.z['original']['closed_negative'],11);self.assertEqual(self.z['original']['inherited_rechecks'],12)
        self.assertEqual(self.z['original']['stats']['nodes'],848691)
    def test_paths(self):
        self.assertEqual(self.z['audit']['short_ideals'],4154);self.assertEqual(self.z['audit']['high_ideals'],5354)
        r=load('g168_repair.json')['rows'][0];u=clone(r['remainder']);p=clone(r['root']);q=quota(u,p,4);h,_=quota_wave(u,q);o=Paths(u,h)
        for e in h.events:check(u,h,o,e['closure'])
    def test_order(self):
        self.assertEqual(self.z['audit']['order_dependence'],dict(ab=[0,2],ba=[1,1],total=2))
    def test_pruning(self):
        self.assertEqual(self.z['audit']['pruning']['prefix_checks'],21381);self.assertEqual(self.z['audit']['pruning']['target_controls'],33)
    def test_alternatives(self):
        self.assertEqual(self.z['alternatives']['retained_certificates'],48);self.assertEqual(self.z['alternatives']['repair_status'],dict(closed_negative=102,capped=36,motif_excluded=6))
    def test_no_reproduction(self):self.assertFalse(self.z['exact_reproduction'])
    def test_small_recovery(self):
        states,tr=phase_states();u=clone(states[9]);v,q,k=ledger_trace(u,tr[9:13]);self.assertTrue(dynamic(u,v,k)['witness']);self.assertTrue(retained(u,v,k)['witness'])
if __name__=='__main__':unittest.main()
