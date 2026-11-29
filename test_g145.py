import json,unittest
from collections import Counter
from g145_verify import replay,orders,fixtures,oracle
from g145_rendezvous import acquire,clone
from g145_demo import replay_guard
class G145(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z=json.load(open('g145_rendezvous.json'));cls.v=json.load(open('g145_verify.json'));cls.g=json.load(open('g145_guarded.json'));cls.rows=cls.z['rows']+cls.v['rows'];cls.c={r['id']:r['maximum'] for r in json.load(open('g136_cores.json'))['rows']};cls.b=json.load(open('g144_branches.json'))['branches']
    def test_local_certificate_negative(self):self.assertEqual(fixtures(),{'positive':1,'negative':4})
    def test_survey(self):
        self.assertEqual(sum(x['counts']['frontiers'] for x in self.z['survey']),2560);self.assertEqual(sum(x['counts']['candidates'] for x in self.z['survey']),895);self.assertEqual(len(self.z['rows']),39)
    def test_holdout(self):
        self.assertEqual(self.v['oracle_frontiers'],400);self.assertEqual(self.v['oracle_gate_subsets'],5670);self.assertEqual(len(self.v['rows']),95);self.assertEqual(sum(x['counts']['abstained'] for x in self.v['survey']),305)
    def test_no_invariant_output(self):
        for p in self.c:self.assertEqual({r['branch'] for r in self.v['rows'] if r['parent']==p},{0,1,2})
    def test_population(self):
        for r in self.rows:
            self.assertEqual(r['bound'],self.c[r['parent']]+self.b[r['branch']]['root_bound']+2*(len(r['gates'])+6));self.assertLessEqual(r['peak'],r['bound']);self.assertLess(r['initial_taps'],2)
        self.assertEqual(sum(r['initial_taps']==0 for r in self.rows),55)
    def test_replay(self):
        for r in self.rows[::13]:self.assertEqual(replay(r),len(r['trace']))
    def test_orders(self):
        for r in self.rows[::11]:self.assertGreater(orders(r)['orders'],0)
        self.assertEqual(self.v['orders']['orders'],27968)
    def test_guarded(self):
        self.assertEqual(len(self.g['rows']),15)
        for r in self.g['rows'][::3]:self.assertEqual(replay_guard(r),160)
    def test_step_counts(self):
        self.assertEqual(self.z['stats']['strand_checks']+self.v['holdout_stats']['strand_checks'],self.v['replay_checks']);self.assertEqual(self.g['stats']['strand_checks'],2400);self.assertEqual(self.g['stats']['guard_steps'],60)
