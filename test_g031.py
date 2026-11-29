"""G-031 regression: branch convergence vs causal post-decoding release."""
import hashlib
import json
import unittest
from pathlib import Path

from g028_handoff import retained
from g031_convergence import (CAP_TYPES, convergence_robustness, expanded_survey,
       helper_survey, post_decode_ablation, qualified_binary, replay_arm,
       run_design, two_port_common_release_probe)

HERE=Path(__file__).resolve().parent

class G031Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((HERE/'g031_results.json').read_text())

    def test_01_reference_decoders_available(self):
        self.assertEqual(len(retained()),6)

    def test_02_search_contains_four_cap_assignments(self):
        self.assertEqual(len(CAP_TYPES),4)

    def test_03_recorded_search_matches_exact_recomputation(self):
        self.assertEqual(expanded_survey(),self.report['expanded_survey'])

    def test_04_search_combinations(self):
        self.assertEqual(self.report['expanded_survey']['counts']['tested_design_readouts'],6376)

    def test_05_binary_mutable_observations(self):
        self.assertEqual(self.report['expanded_survey']['counts']['distinct_mutable_readouts'],882)

    def test_06_common_release_observations(self):
        self.assertEqual(self.report['expanded_survey']['counts']['both_release_readouts'],4)

    def test_07_no_same_port_full_decoder(self):
        self.assertEqual(self.report['expanded_survey']['counts'].get('both_release_and_binary_decode',0),0)

    def test_08_common_release_is_two_unique_designs(self):
        v=self.report['expanded_survey']['both_release_cases']
        self.assertEqual(len({(x['decoder'],str(x['taps']),str(x['cap_symbols'])) for x in v}),2)

    def test_09_common_release_port1_not_binary(self):
        self.assertTrue(all(not x['output_distinct'] for x in self.report['expanded_survey']['both_release_cases'] if x['observed_port']==1))

    def test_10_common_release_port2_not_mutable(self):
        self.assertTrue(all(not x['both_mutable'] for x in self.report['expanded_survey']['both_release_cases'] if x['observed_port']==2))

    def test_11_two_port_positive_cooccurrence(self):
        w=self.report['two_port_common_release']
        x,y=(w['arms'][s]['treatment'] for s in ('gamma','delta'))
        self.assertNotEqual(x['after'],y['after'])
        self.assertTrue(x['released'] and y['released'])
        self.assertTrue(x['same_successor_survives'] and y['same_successor_survives'])

    def test_12_two_port_no_mutable_discriminating_output(self):
        w=self.report['two_port_common_release']
        for s in ('gamma','delta'):
            self.assertFalse(w['arms'][s]['treatment']['receiver_mutable'])
            self.assertTrue(w['arms'][s]['port1_readout']['receiver_mutable'])

    def test_13_two_port_predecoded_cut_still_releases(self):
        w=self.report['two_port_common_release']
        for s in ('gamma','delta'):
            self.assertTrue(w['arms'][s]['pre_decoding_port2_cut']['released'])

    def test_14_two_port_postdecoded_cut_still_releases(self):
        w=self.report['two_port_common_release']
        for s in ('gamma','delta'):
            x=w['arms'][s]['post_decoding_port2_cut']
            self.assertTrue(x['post_cut_effective'] and x['released'])

    def test_15_two_port_latch_cuts_prevent_release(self):
        w=self.report['two_port_common_release']
        for s in ('gamma','delta'):
            for key in ('cap_a_cut','cap_b_cut'):
                self.assertFalse(w['arms'][s][key]['released'])

    def test_16_two_port_delivery_cuts_prevent_release(self):
        w=self.report['two_port_common_release']
        self.assertTrue(all(not w['arms'][s]['delivery_cut']['released'] for s in ('gamma','delta')))

    def test_17_control_without_contact(self):
        self.assertFalse(self.report['two_port_common_release']['no_contact']['released'])

    def test_18_first_witness_post_decode_readout_cut(self):
        w=self.report['causal_witness']['arms']['gamma']
        self.assertTrue(w['treatment']['released'])
        self.assertTrue(w['receiver_post_change_cut']['released'])
        self.assertFalse(w['latch_a_cut']['released'])

    def test_19_helper_holdout_short_reproduction(self):
        h=helper_survey(seed=31991,attempts=200)
        self.assertEqual(h['counts'].get('full_convergence',0),0)

    def test_20_two_cohorts_reported_and_negative(self):
        for k in ('helper_exploration','helper_holdout'):
            self.assertEqual(self.report[k]['counts'].get('full_convergence',0),0)
        self.assertEqual(self.report['helper_exploration']['attempts']+self.report['helper_holdout']['attempts'],37000)

    def test_21_replay_every_native_and_external_event(self):
        a=[x for branch in self.report['causal_witness']['arms'].values() for x in branch.values()]
        a.extend(x for branch in self.report['two_port_common_release']['arms'].values() for name,x in branch.items() if name!='port1_readout')
        a.append(self.report['two_port_common_release']['no_contact'])
        self.assertEqual(sum(replay_arm(x) for x in a),self.report['archived_native_rewrites'])
        self.assertEqual(self.report['archived_host_ablations'],sum(sum(e['type']=='host_ablation' for e in x['events']) for x in a))

    def test_22_robustness_128_id_checks_suffice(self):
        x=convergence_robustness(relabels=8,random_seeds=1)['counts']
        self.assertEqual(x['id_passed'],x['id_comparisons'])

    def test_23_full_robustness_in_report(self):
        x=self.report['convergence_robustness']['counts']
        self.assertEqual(x['id_comparisons'],256)
        self.assertEqual(x['id_passed'],256)
        self.assertEqual(x['scheduler_passed'],x['scheduler_comparisons'])

    def test_24_original_kernel_hash(self):
        h=hashlib.sha256((HERE/'genesis_kernel.py').read_bytes()).hexdigest()
        self.assertEqual(h,self.report['founding_kernel_sha256'])
        self.assertEqual(h,'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')

    def test_25_primary_objective_not_met(self):
        self.assertFalse(self.report['primary_objective_met'])
        self.assertFalse(self.report['two_port_common_release']['causal_postdecode_release'])

if __name__=='__main__':unittest.main()
