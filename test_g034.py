"""G-034 regression: observed auxiliary leaf is not a native release mediator."""
import hashlib
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g034_leaf_lemma import (make_random_world,leaf_equivalent,trial,survey,
                             replay_one,principal_port_negative_control)
from g034_mediation import (original_states,checkpoint,resume,assess,design,
                            window_audit,exhaustive_one_swap,baseline_audit,
                            replay_baseline,survey as mediation_survey,
                            candidate_robustness)
from g030_coupling import sever

HERE=Path(__file__).resolve().parent

class G034Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((HERE/'g034_results.json').read_text())

    def test_founding_kernel_exact_sha(self):
        self.assertEqual(hashlib.sha256((HERE/'genesis_kernel.py').read_bytes()).hexdigest(),
                         self.data['founding_kernel_sha256'])
        self.assertEqual(self.data['founding_kernel_sha256'],
                         '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')

    def test_leaf_variants_both_present(self):
        x=self.data['auxiliary_leaf_invariance']['counts']
        self.assertEqual(x['variant_free'],4000)
        self.assertEqual(x['variant_aux-linked'],4000)

    def test_leaf_trials_all_passed(self):
        self.assertEqual(self.data['auxiliary_leaf_invariance']['counts']['trials_passed'],8000)

    def test_leaf_all_six_native_rules_exercised(self):
        self.assertEqual(set(self.data['auxiliary_leaf_invariance']['native_rules']),
                         {'gamma-gamma','delta-delta','gamma-delta','gamma-epsilon','delta-epsilon','epsilon-epsilon'})

    def test_leaf_rewrite_count_consistency(self):
        counts=self.data['auxiliary_leaf_invariance']['native_rules']
        self.assertEqual(sum(counts.values()),self.data['auxiliary_leaf_invariance']['counts']['native_rewrites'])

    def test_leaf_censored_receiver_cases_not_advanced(self):
        x=self.data['auxiliary_leaf_invariance']['counts']
        self.assertGreater(x['receiver_activation_censored'],0)
        self.assertEqual(x['quiescent_within_horizon']+x['horizon_limited']+
                         x['receiver_activation_censored'],x['trials_passed'])

    def test_leaf_randomized_examples(self):
        for variant in ('free','aux-linked'):
            for seed in range(70):
                with self.subTest(variant=variant,seed=seed):
                    self.assertGreaterEqual(trial(seed,variant=variant)['native_rewrites'],0)

    def test_random_observer_is_auxiliary_and_connected(self):
        for variant in ('free','aux-linked'):
            u,p=make_random_world(3001,variant=variant)
            self.assertEqual(p[1],2)
            self.assertIn(p,u.wires)
            v=Universe.from_state(u.state());sever(v,p)
            self.assertTrue(leaf_equivalent(u,v,p))

    def test_leaf_archived_histories_replay(self):
        for history in self.data['auxiliary_leaf_invariance']['histories']:
            self.assertEqual(replay_one(history),len(history['events']))

    def test_leaf_small_survey_deterministic(self):
        self.assertEqual(survey(12345,20,horizon=6,archive=2),
                         survey(12345,20,horizon=6,archive=2))

    def test_principal_cut_breaks_active_pair(self):
        result=principal_port_negative_control()
        self.assertTrue(result['original_active_pairs'])
        self.assertEqual(result['after_principal_cut_active_pairs'],[])
        self.assertEqual(result,self.data['principal_port_negative_control'])

    def test_baseline_has_two_branches_each(self):
        self.assertEqual(set(self.data['baseline']),set(original_states()))
        for arms in self.data['baseline'].values():
            self.assertEqual(set(arms),{'gamma','delta'})

    def test_baseline_archive_replays(self):
        for arms in self.data['baseline'].values():
            for arm in arms.values():
                rewrites,cuts=replay_baseline(arm)
                self.assertGreater(rewrites,0)
                self.assertEqual(cuts,1)

    def test_original_reference_output_cut_does_not_block(self):
        for sym in ('gamma','delta'):
            case=self.data['baseline']['two_port_reference'][sym]
            self.assertTrue(case['unintervened']['released'])
            self.assertTrue(case['observed_cut']['released'])
            self.assertTrue(case['observed_cut']['cut_effective'])

    def test_mutable_witness_two_symbols_distinct(self):
        arms=self.data['baseline']['g033_mutable_witness']
        ga=arms['gamma']['unintervened'];de=arms['delta']['unintervened']
        self.assertNotEqual(ga['output'],de['output'])
        self.assertTrue(ga['mutable'] and de['mutable'])

    def test_mutable_witness_output_cut_does_not_block(self):
        for sym in ('gamma','delta'):
            arm=self.data['baseline']['g033_mutable_witness'][sym]
            self.assertTrue(arm['unintervened']['released'])
            self.assertTrue(arm['observed_cut']['released'])
            self.assertTrue(arm['observed_cut']['cut_effective'])

    def test_time_local_cases_maintain_release(self):
        for name,arms in self.data['time_local_interventions'].items():
            for sym,arm in arms.items():
                with self.subTest(case=name,symbol=sym):
                    self.assertTrue(arm['all_observed_cuts_retain_release'])
                    self.assertGreater(arm['check_count'],0)

    def test_time_local_count(self):
        self.assertEqual(sum(arm['check_count'] for branches in
                             self.data['time_local_interventions'].values()
                             for arm in branches.values()),23)

    def test_all_one_swap_wirings_enumerated(self):
        for v in self.data['exhaustive_one_swap'].values():
            self.assertEqual(v['attempts'] if 'attempts' in v else v['counts']['attempts'],272)
            self.assertEqual(v['initial_wire_count'],17)

    def test_one_swap_qualifying_but_no_mediation(self):
        x=self.data['exhaustive_one_swap']['g033_mutable_witness']
        self.assertEqual(x['counts']['distinguishable_mutable_both_release'],42)
        self.assertEqual(x['mediated_examples'],[])

    def test_survey_attempts_and_qualifiers(self):
        self.assertEqual(self.data['search']['attempts'],4000)
        self.assertEqual(self.data['holdout']['attempts'],4000)
        self.assertEqual(self.data['search']['counts']['distinct_mutable_common_release'],61)
        self.assertEqual(self.data['holdout']['counts']['distinct_mutable_common_release'],46)

    def test_survey_unique_graphs(self):
        self.assertEqual(self.data['search']['counts']['unique_distinct_mutable_common_release_graphs'],16)
        self.assertEqual(self.data['holdout']['counts']['unique_distinct_mutable_common_release_graphs'],15)

    def test_survey_no_mediator(self):
        for key in ('search','holdout'):
            x=self.data[key]
            self.assertEqual(x['mediated_examples'],[])
            self.assertEqual(x['counts'].get('output_cut_blocks_both',0),0)
            self.assertEqual(x['counts'].get('one_output_cut_blocks',0),0)
            self.assertEqual(x['counts']['both_output_cuts_release'],
                             x['counts']['distinct_mutable_common_release'])

    def test_qualifying_graph_examples_recompute(self):
        for key in ('search','holdout'):
            for item in self.data[key]['common_release_examples']:
                self.assertEqual(assess(item['design']['state']),item['assessment'])

    def test_selected_robustness(self):
        x=self.data['selected_robustness']['counts']
        self.assertEqual(x['arms'],148)
        self.assertEqual(x['paired_distinct_mutable_release_and_output_cut_nonmediation'],74)

    def test_selected_robustness_fresh_subset(self):
        x=candidate_robustness(original_states()['g033_mutable_witness'],relabels=3,scheduler_seeds=2)
        self.assertEqual(x['counts']['paired_distinct_mutable_release_and_output_cut_nonmediation'],7)

    def test_small_random_designs_deterministic(self):
        self.assertEqual(mediation_survey(34034,18),mediation_survey(34034,18))

    def test_no_contact_native_interaction(self):
        for name,state in original_states().items():
            u=Universe.from_state(state)
            self.assertEqual(u.active_pairs(),[])

    def test_mutable_decoding_not_equated_with_mediation(self):
        self.assertFalse(self.data['objective_met'])
        self.assertIn('surviving',self.data['scoped_lemma'])

if __name__=='__main__':unittest.main()
