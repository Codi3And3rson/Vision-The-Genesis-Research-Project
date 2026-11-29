import unittest,json,collections
from g142_acquire import acquire
from g142_context import neighborhood
from g135_identity import clone
from g141_demo import replay
from g142_verify import replay_blind

class G142(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=json.load(open('g142_acquire.json'));cls.b=json.load(open('g142_context.json'));cls.c=json.load(open('g142_pair.json'));cls.v=json.load(open('g142_verify.json'))
    def test_present_only_counts(self):
        self.assertEqual(sum(r['frontiers'] for r in self.a['stats']),2976);self.assertEqual(sum(r['candidates'] for r in self.a['stats']),335);self.assertEqual(self.a['rules'],[])
    def test_fixed_counterexamples(self):
        h=collections.Counter(x['outcome'] for r in self.a['fixed_rows'] for x in r['rows']);self.assertEqual(h,{'mixed':148,'outside':91,'0312':4,'0123':1})
    def test_heldout(self):
        self.assertEqual(self.b['holdout_frontiers'],200);self.assertEqual(sum(r['split']=='holdout' for r in self.b['records']),90);self.assertEqual(self.b['rules'],[])
        self.assertEqual([r['seen'] for r in self.v['predictive_audit']],[88,0,0,0]);self.assertEqual(sum(r['positive_predictions'] for r in self.v['predictive_audit']),0)
    def test_identical_interface_different_phase(self):
        rows=self.c['realized'];self.assertEqual(len(rows),3);self.assertTrue(all(r['assignment']==rows[0]['assignment'] and r['resource_signature']==rows[0]['resource_signature'] for r in rows));self.assertEqual({r['daughter_ceiling'] for r in rows if r['parent']=='72'},{112,128})
        for r in rows:replay(r,64)
    def test_fresh_positive(self):
        r=next(r for r in self.b['realized'] if ':new2:' in r['source_trial']);self.assertEqual(r['daughter_ceiling'],128);replay(r,64)
    def test_invalid_replays(self):
        h=collections.Counter(replay_blind(r)['status'] for r in self.b['blind']+self.c['rows'] if 'classification' in r);self.assertEqual(h,{'period_replayed':8,'growth':6,'non_scc_return':2,'population_limit':1})
    def test_locality(self):
        self.assertEqual(self.v['component_locality_steps'],2560);self.assertGreater(self.v['surviving_free_port_checks'],0);self.assertEqual(self.v['relabel_candidate_checks'],279);self.assertEqual(self.v['future_outcome_rechecks'],232)
