"""G-036: native successor choice, specificity, causal interventions, and replay."""
import hashlib
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g030_coupling import sever
from g033_factoring import checkpoint
from g035_active_carrier import carrier_at_checkpoint
from g036_selector import (ROOT,KERNEL_SHA,SYMBOLS,build,first,available,status,
                           panel,robustness,checkpoint_arm,second_input,
                           replay_trace,replay_checkpoint,verify)

class G036Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'g036_results.json').read_text())

    def test_01_kernel_hash(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
        self.assertEqual(self.data['founding_kernel_sha256'],KERNEL_SHA)
    def test_02_initial_state_dormant(self):
        w,r=build();self.assertEqual(w.active_pairs(),[]);self.assertEqual(available(w,r),[])
    def test_03_both_successors_prebuilt(self):
        w,r=build();self.assertEqual(status(w,r),{'primary':'protected','alternate':'protected'})
    def test_04_selector_is_gamma(self):
        w,r=build();self.assertEqual(w.agents[r['selector']],'gamma')
    def test_05_alternate_is_delta(self):
        w,r=build();self.assertEqual(w.agents[r['alternate']],'delta')
    def test_06_marker_bridge_provenance(self):
        w,r=build();self.assertEqual(w.wires[(r['selector'],0)],(r['cap_b'],1))
    def test_07_marker_to_alternate_principal(self):
        w,r=build();self.assertEqual(w.wires[(r['selector'],1)],(r['alternate'],0))
    def test_08_same_initial_world_for_both(self):
        self.assertEqual(self.data['first_arms']['gamma']['initial_state'],self.data['first_arms']['delta']['initial_state'])
    def test_09_host_attachment_is_not_native(self):
        for s in SYMBOLS:
            a=self.data['first_arms'][s];u=Universe.from_state(a['initial_state'])
            u.agents[a['roles']['payload']]=s
            self.assertEqual(u.state(),a['prepared_state'])
            u.connect((a['roles']['input_carrier'],0),(a['roles']['head'],0))
            self.assertEqual(u.state(),a['contacted_state'])
    def test_10_no_input_stays_dormant(self):
        u,r=build();self.assertFalse(u.active_pairs());self.assertFalse(available(u,r))
    def test_11_gamma_primary_is_only_free_dock(self):
        a=self.data['first_arms']['gamma'];self.assertEqual(a['available_dock'],['primary']);self.assertEqual(a['status']['alternate'],'protected')
    def test_12_delta_alternate_is_only_free_dock(self):
        a=self.data['first_arms']['delta'];self.assertEqual(a['available_dock'],['alternate']);self.assertEqual(a['status']['primary'],'consumed')
    def test_13_no_host_selection_of_gate(self):
        for s in SYMBOLS:
            a=self.data['first_arms'][s];self.assertTrue(a['contact_externally']);self.assertTrue(a['first_input_prepared_externally'])
            self.assertIsNone(a['host_intervention']);self.assertEqual(len(a['available_dock']),1)
    def test_14_distinct_receiver_output(self):
        g,d=(self.data['first_arms'][s] for s in SYMBOLS)
        self.assertNotEqual(g['receiver_readout'],d['receiver_readout'])
        self.assertEqual(g['receiver_readout']['peer_port'],2)
        self.assertEqual(d['receiver_readout']['peer_port'],1)
    def test_15_receiver_survives_and_is_mutable(self):
        for s in SYMBOLS:
            a=self.data['first_arms'][s];self.assertTrue(a['receiver_survives'] and a['receiver_mutable'] and a['quiescent'])
    def test_16_no_external_rewiring_during_drain(self):
        for s in SYMBOLS:
            a=self.data['first_arms'][s];self.assertTrue(all(e['kind']=='native_rewrite' for e in a['events']))
            self.assertEqual(len(a['events']),a['native_rewrites'])
    def test_17_first_event_histories_replay(self):
        self.assertEqual(sum(replay_trace(a) for a in self.data['first_arms'].values()),11)
    def test_18_carrier_active_after_decode(self):
        for s in SYMBOLS:
            cp=checkpoint(s,initial_override=self.data['initial_world'])
            self.assertIsNotNone(cp)
            self.assertIsNotNone(carrier_at_checkpoint(cp))
    def test_19_carrier_cut_blocks_both(self):
        for s in SYMBOLS:
            a=self.data['postdecode_interventions'][s]['cut_carrier'];self.assertEqual(a['available_dock'],[])
            self.assertEqual(a['status'],{'primary':'protected','alternate':'protected'})
    def test_20_passive_output_cut_not_causal_to_choice(self):
        for s in SYMBOLS:
            a=self.data['postdecode_interventions'][s]
            self.assertEqual(a['none']['available_dock'],a['cut_output']['available_dock'])
    def test_21_gamma_bridge_cut_does_not_change_selected_gate(self):
        a=self.data['postdecode_interventions']['gamma'];self.assertEqual(a['cut_selector_bridge']['available_dock'],['primary'])
    def test_22_delta_bridge_cut_changes_selector_choice(self):
        a=self.data['postdecode_interventions']['delta']
        self.assertEqual(a['none']['available_dock'],['alternate'])
        self.assertEqual(a['cut_selector_bridge']['available_dock'],['primary'])
        self.assertEqual(a['none']['receiver_readout'],a['cut_selector_bridge']['receiver_readout'])
    def test_23_bridge_cut_is_not_direct_gate_unlock(self):
        arm=self.data['postdecode_interventions']['delta']['cut_selector_bridge'];cp=arm['checkpoint']
        u=Universe.from_state(cp['state']);r=arm['roles']
        self.assertEqual(available(u,r),[])
        sever(u,(r['cap_b'],1));self.assertEqual(available(u,r),[])
    def test_24_flip_carrier_alters_branch_path(self):
        for s in SYMBOLS:
            a=self.data['postdecode_interventions'][s]
            self.assertNotEqual(a['none']['status'],a['flip_carrier']['status'])
    def test_25_checkpoint_histories_replay(self):
        n=sum(replay_checkpoint(arm) for controls in self.data['postdecode_interventions'].values() for arm in controls.values())
        self.assertGreater(n,20)
    def test_26_all_four_two_message_dock_contacts(self):
        self.assertEqual(set(self.data['two_message_continuations']), {'gammagamma','gammadelta','deltagamma','deltadelta'})
        for word,a in self.data['two_message_continuations'].items():
            self.assertGreater(a['native_rewrites_for_second'],0)
            self.assertTrue(a['receiver_survives'] and a['quiescent'])
    def test_27_second_packets_not_decoded(self):
        self.assertTrue(all(not a['receiver_changed_by_second'] for a in self.data['two_message_continuations'].values()))
        self.assertFalse(self.data['objective_reusable_two_message_decoder_met'])
    def test_28_exhaustive_local_family(self):
        self.assertEqual(self.data['design_panel']['counts']['enumerated'],72)
        self.assertEqual(self.data['design_panel']['counts']['bit_selective'],6)
    def test_29_panel_recomputes(self):
        self.assertEqual(json.loads(json.dumps(panel())),self.data['design_panel'])
    def test_30_robustness_all_paired_conditions(self):
        c=self.data['robustness']['counts']
        self.assertEqual(c['paired_conditions'],98);self.assertEqual(c['arms'],196)
        self.assertEqual(c['paired_selective'],98)
    def test_31_small_robustness_independent(self):
        self.assertEqual(robustness(4,4)['counts']['paired_selective'],10)
    def test_32_selected_design_has_no_hardcoded_generated_ids(self):
        for s in SYMBOLS:
            a=checkpoint_arm(s)
            self.assertEqual(a['status'],self.data['first_arms'][s]['status'])
    def test_33_no_life_or_selfrenewal_claim(self):
        self.assertTrue(self.data['objective_branch_selection_met'])
        self.assertTrue(any('finite' in x.lower() for x in self.data['limitations']))
    def test_34_active_carrier_port_swap_changes_selection(self):
        delta=self.data['postdecode_interventions']['delta']
        self.assertEqual(delta['swap_carrier_aux']['available_dock'],['primary'])
        self.assertEqual(delta['none']['available_dock'],['alternate'])
        self.assertEqual(delta['none']['receiver_readout'],delta['swap_carrier_aux']['receiver_readout'])

    def test_35_verify_archived_replay(self):
        x=verify(ROOT/'g036_results.json')
        self.assertEqual(x['first_replays'],2)
        self.assertEqual(x['checkpoint_replays'],12)
        self.assertEqual(x['two_message_replays'],4)

if __name__=='__main__':unittest.main()
