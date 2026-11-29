"""G-030 regression tests: branch-selective release vs output-dependent release."""
import hashlib
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe
from g016_port import token
from g028_handoff import retained
from g029_release import DOCK,available_dock
from g030_coupling import (SELECTED_INDEX,TAP_EXAMPLES,arm,build,causal_witness,
                           helper_survey,qualifies_readout,replay_arm,robustness,tap_survey)

ROOT=Path(__file__).resolve().parent
class G030Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=retained()[SELECTED_INDEX]
        cls.taps=TAP_EXAMPLES[SELECTED_INDEX]
        cls.saved=json.loads((ROOT/'g030_results.json').read_text())

    def test_01_all_decoder_witnesses_preserved(self):
        self.assertEqual(len(retained()),6)

    def test_02_initial_graph_quiescent(self):
        u,_,_=build(self.c,self.taps)
        self.assertEqual(u.active_pairs(),[])

    def test_03_one_free_dock_gate_initially(self):
        u,loc,r=build(self.c,self.taps)
        self.assertEqual(available_dock(u,loc),[r['head']])

    def test_04_next_gate_initially_protected(self):
        u,_,r=build(self.c,self.taps)
        self.assertIn((r['next_gate'],0),u.wires)

    def test_05_both_binary_inputs_change_receiver(self):
        self.assertTrue(arm(self.c,self.taps,'gamma')['changed'])
        self.assertTrue(arm(self.c,self.taps,'delta')['changed'])

    def test_06_both_outputs_distinct(self):
        a=arm(self.c,self.taps,'gamma');b=arm(self.c,self.taps,'delta')
        self.assertTrue(qualifies_readout(a,b))

    def test_07_both_receiver_ports_remain_mutable(self):
        for s in ('gamma','delta'):
            v=arm(self.c,self.taps,s)
            self.assertTrue(v['receiver_survives'] and v['receiver_mutable'])

    def test_08_gamma_releases_next_gate(self):
        v=arm(self.c,self.taps,'gamma')
        self.assertTrue(v['released'] and v['successor_survives'])

    def test_09_delta_does_not_release_next_gate(self):
        v=arm(self.c,self.taps,'delta')
        self.assertFalse(v['released'])
        self.assertTrue(v['successor_survives'])

    def test_10_gamma_dock_exposes_next_gate(self):
        self.assertTrue(arm(self.c,self.taps,'gamma')['unique_successor_dock'])
        self.assertFalse(arm(self.c,self.taps,'delta')['unique_successor_dock'])

    def test_11_no_contact_does_not_release(self):
        v=arm(self.c,self.taps,'gamma',contact=False)
        self.assertFalse(v['released'] or v['changed'])
        self.assertEqual(v['native_rewrites'],0)

    def test_12_delivery_cut_prevents_release(self):
        v=arm(self.c,self.taps,'gamma',cut='delivery')
        self.assertFalse(v['released'] or v['changed'])

    def test_13_receiver_output_cut_does_not_prevent_release(self):
        v=arm(self.c,self.taps,'gamma',cut='receiver')
        self.assertTrue(v['released'])
        self.assertEqual(v['after']['status'],'free')

    def test_14_both_release_tap_cuts_prevent_gamma_release(self):
        for s in ('latch_a','latch_b'):
            self.assertFalse(arm(self.c,self.taps,'gamma',cut=s)['released'])

    def test_15_carrier_does_not_release_independently(self):
        for s in ('gamma','delta'):
            v=arm(self.c,self.taps,s,cut='delivery')
            self.assertFalse(v['released'])

    def test_16_host_attaching_packet_cannot_edit_output(self):
        for x in self.saved['archive'].values():
            u=Universe.from_state(x['attached_state'])
            self.assertEqual(token(u,(x['roles']['receiver'],1)),x['before'])

    def test_17_all_causal_histories_replay(self):
        n=sum(replay_arm(x) for x in self.saved['archive'].values())
        self.assertEqual(n,self.saved['archived_native_rewrites'])

    def test_18_replay_not_same_as_hash_only(self):
        for x in self.saved['archive'].values():
            self.assertEqual(len(x['events']),x['native_rewrites'])
            self.assertEqual(x['events'][-1]['world_hash'],x['final_hash']) if x['events'] else None

    def test_19_node_relabel_robustness(self):
        x=robustness(relabels=8,random_seeds=1)
        self.assertEqual(x['relabel_checks'],x['relabel_passed'])

    def test_20_scheduler_robustness(self):
        x=robustness(relabels=1,random_seeds=4)
        self.assertEqual(x['scheduler_checks'],x['scheduler_passed'])

    def test_21_tap_pair_survey(self):
        self.assertEqual(tap_survey(),self.saved['tap_survey'])

    def test_22_tap_survey_counts(self):
        x=self.saved['tap_survey']['counts']
        self.assertEqual(x['designs'],797)
        self.assertEqual(x['branch_selective_releases'],2)
        self.assertEqual(x.get('both_release_distinct_mutable',0),0)

    def test_23_random_helpers_short_holdout(self):
        x=helper_survey(seed=30130,attempts=300)
        self.assertEqual(x['attempts'],300)
        self.assertEqual(x['counts'].get('both_release_distinct_mutable',0),0)

    def test_24_random_helper_full_report_is_bounded(self):
        x=self.saved['helper_survey']
        self.assertEqual(x['attempts'],25000)
        self.assertEqual(x['counts']['valid_both_arms'],20929)
        self.assertEqual(x['counts'].get('both_release',0),0)

    def test_25_full_robustness_summary(self):
        x=self.saved['robustness']
        self.assertEqual(x['relabel_checks'],64)
        self.assertEqual(x['relabel_passed'],64)
        self.assertEqual(x['scheduler_checks'],48)
        self.assertEqual(x['scheduler_passed'],48)

    def test_26_foundation_is_unchanged(self):
        known={'genesis_kernel.py':'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2',
               'genesis_explorer.py':'fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'}
        for file,sha in known.items():
            self.assertEqual(hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),sha)

    def test_27_primary_objective_not_met(self):
        self.assertFalse(self.saved['primary_objective_met'])
        self.assertTrue(self.saved['coupled_branch_selective_latch_found'])

if __name__=='__main__':unittest.main()
