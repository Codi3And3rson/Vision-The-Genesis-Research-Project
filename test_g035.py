"""G-035: exact active-carrier provenance, counterfactual causality, bounded screening."""
import hashlib
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe, digest
from g035_active_carrier import (KERNEL_SHA, SYMS, ROOT, archive, paired_assay,
  carrier_at_checkpoint, carrier_creation_provenance, continue_after,
  no_input_control, replay_arm, robustness, screen, verify)
from g034_mediation import original_states
from g033_factoring import checkpoint

class G035Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'g035_results.json').read_text())
        cls.ex = cls.data['archive']
        cls.arms = cls.ex['arms']

    def test_founding_kernel_hash_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
        self.assertEqual(self.data['founding_kernel_sha256'],KERNEL_SHA)

    def test_shared_initial_graph(self):
        st=self.ex['starting_graph']
        self.assertEqual(digest(st),self.ex['starting_graph_sha256'])
        self.assertEqual(st,original_states()['g033_mutable_witness'])
        for s in SYMS:self.assertEqual(self.arms[s]['checkpoint']['initial_state'],st)

    def test_no_input_dormant_and_successor_locked(self):
        x=no_input_control(self.ex['starting_graph'])
        self.assertEqual(x,self.ex['no_input_control'])
        self.assertEqual(x['native_active_pairs'],[])
        self.assertTrue(x['successor_locked'] and x['successor_survives'])

    def test_source_pre_contact_unchanged_except_input_symbol(self):
        for s in SYMS:
            cp=self.arms[s]['checkpoint'];pre=Universe.from_state(cp['initial_state'])
            self.assertFalse(pre.active_pairs())
            pre.agents[cp['roles']['payload']]=s
            pre.connect((cp['roles']['carrier'],0),(cp['roles']['head'],0))
            self.assertEqual(pre.state(),cp['attached_state'])

    def test_both_inputs_output_change_after_native_rewrite(self):
        for s in SYMS:
            cp=self.arms[s]['checkpoint']
            self.assertGreater(cp['step'],0)
            self.assertNotEqual(cp['before'],self.arms[s]['arms']['none']['postdecode_output'])

    def test_gamma_delta_readout_distinguishable(self):
        a,b=(self.arms[s]['arms']['none'] for s in SYMS)
        self.assertNotEqual(a['final_output'],b['final_output'])
        self.assertEqual(a['final_output']['peer_port'],2)
        self.assertEqual(b['final_output']['peer_port'],1)

    def test_receiver_survives_and_mutable(self):
        for s in SYMS:
            case=self.arms[s]['arms']['none']
            self.assertTrue(case['receiver_survives'] and case['receiver_mutable'])

    def test_gate_released_only_by_native_carrier_consumption(self):
        for s in SYMS:
            sig=self.arms[s]['signature'];normal=self.arms[s]['arms']['none']
            self.assertTrue(normal['released'])
            self.assertIn(sig['carrier_node'],normal['release_pair'])
            self.assertIn(sig['partner_node'],normal['release_pair'])
            self.assertTrue(normal['gate_survives'])

    def test_carrier_detected_by_port_topology(self):
        for s in SYMS:
            cp=self.arms[s]['checkpoint'];sig=self.arms[s]['signature']
            self.assertEqual(carrier_at_checkpoint(cp),sig)
            u=Universe.from_state(cp['state'])
            self.assertEqual(u.wires[(cp['roles']['next_gate'],0)],
                            (sig['carrier_node'],sig['gate_attached_aux']))

    def test_two_branches_use_different_carrier_aux_ports(self):
        self.assertEqual(self.arms['gamma']['signature']['gate_attached_aux'],2)
        self.assertEqual(self.arms['delta']['signature']['gate_attached_aux'],1)

    def test_pair_partner_changes_by_input(self):
        self.assertNotEqual(self.arms['gamma']['signature']['native_pair'],
                            self.arms['delta']['signature']['native_pair'])

    def test_carrier_is_created_by_different_native_ancestries(self):
        x={s:self.arms[s]['creation_provenance'] for s in SYMS}
        self.assertEqual({x[s]['rule'] for s in SYMS},{'gamma-delta'})
        self.assertEqual(x['gamma']['consumed_pair'],[2,10])
        self.assertEqual(x['delta']['consumed_pair'],[11,14])
        self.assertNotEqual(x['gamma']['consumed_pair'],x['delta']['consumed_pair'])
        for s in SYMS:self.assertEqual(x[s],carrier_creation_provenance(self.arms[s]['checkpoint'],self.arms[s]['signature']))

    def test_carrier_principal_cuts_block_release(self):
        for s in SYMS:
            case=self.arms[s]['arms']['cut_carrier']
            self.assertTrue(case['action']['changed'])
            self.assertFalse(case['released'])
            self.assertTrue(case['receiver_survives'] and case['receiver_mutable'])

    def test_passive_readout_cuts_do_not_block_release(self):
        for s in SYMS:
            case=self.arms[s]['arms']['cut_output']
            self.assertTrue(case['action']['changed'])
            self.assertTrue(case['released'])

    def test_flip_carrier_type_blocks_release_both(self):
        for s in SYMS:
            case=self.arms[s]['arms']['flip_carrier']
            self.assertTrue(case['action']['changed'])
            self.assertFalse(case['released'])

    def test_flip_active_pair_partner_type_blocks_release(self):
        for s in SYMS:
            self.assertFalse(self.arms[s]['arms']['flip_partner']['released'])

    def test_receiver_symbol_control_does_not_block_release(self):
        for s in SYMS:
            case=self.arms[s]['arms']['flip_receiver']
            self.assertTrue(case['released'])
            self.assertTrue(case['receiver_mutable'])

    def test_cross_port_swap_is_not_a_universal_semantic_decoder(self):
        self.assertFalse(self.arms['gamma']['arms']['swap_carrier_aux']['released'])
        self.assertTrue(self.arms['delta']['arms']['swap_carrier_aux']['released'])

    def test_every_archived_history_hash_replays(self):
        histories=0;native=0
        for s in SYMS:
            b=self.arms[s]
            for arm in b['arms'].values():
                native+=replay_arm(b['checkpoint'],b['signature'],arm)
                histories+=1
        self.assertEqual(histories,14)
        self.assertEqual(native,79)

    def test_complete_archive_basic_verifier(self):
        x=verify(ROOT/'g035_results.json')
        self.assertEqual(x['histories_replayed'],14)
        self.assertTrue(x['baseline_witness_verified'])

    def test_operational_assay_retains_limitations(self):
        x=paired_assay(self.ex['starting_graph'])
        self.assertTrue(x['operational_active_mediation'])
        self.assertFalse(x['semantic_bit_selective_gate_release_demonstrated'])
        self.assertFalse(self.data['semantic_control_proved'])

    def test_two_holdout_searches_and_attempt_counts(self):
        self.assertEqual([x['seed'] for x in self.data['searches']],[35035,35036])
        self.assertEqual([x['counts']['attempts'] for x in self.data['searches']],[3000,3000])

    def test_holdouts_find_operational_witnesses(self):
        totals=[x['counts']['operational_active_mediation'] for x in self.data['searches']]
        self.assertEqual(totals,[39,39])
        self.assertEqual([x['counts']['distinct_labeled_positive_graphs'] for x in self.data['searches']],[15,14])

    def test_holdout_examples_reexecute(self):
        for x in self.data['searches']:
            for ex in x['examples']:
                y=paired_assay(ex['design']['state'])
                self.assertTrue(y['operational_active_mediation'])
                self.assertEqual({s:y['branches'][s]['signature'] for s in SYMS},ex['signature'])

    def test_small_seeded_screen_is_deterministic(self):
        self.assertEqual(screen(1992,25),screen(1992,25))

    def test_robustness_reports_partial_window(self):
        x=self.data['robustness']['counts']
        self.assertEqual(x['paired_conditions'],78)
        self.assertEqual(x['full_operational_pass'],21)
        self.assertEqual(x['failed_conditions'],57)
        self.assertGreater(x['failed_conditions'],0)

    def test_other_schedules_must_not_be_silent_successes(self):
        xs=self.data['robustness']['exceptions']
        self.assertTrue(xs)
        self.assertIn('reason',xs[0])

    def test_foundation_not_universe_life_claim(self):
        self.assertTrue(self.data['objective_met_operational'])
        self.assertFalse(self.data['semantic_control_proved'])
        self.assertTrue(any('one-use' in s for s in self.data['limitations']))

if __name__ == '__main__': unittest.main()
