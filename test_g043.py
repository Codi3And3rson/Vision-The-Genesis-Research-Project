"""G-043 focused scientific boundary regression suite, stdlib unittest."""
import itertools
import json
import unittest
from genesis_kernel import Universe, digest
from g016_port import token
from g043_service import (KERNEL_SHA,ROOT,SHAPES,SYMS,quiescent_seed,original_seed_edges,
                          packet_contact,trial,survey,active_seed,active_counterfactual,
                          active_controls,packet_only_control,witness_trials,study,repeat_two_aux_pulses)
from g043_verify_package import replay_witness,replay_clock,replay_packet_only,replay_repeated_two_aux

class SeedContracts(unittest.TestCase):
    def test_founding_kernel_sha(self):
        import hashlib
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(), KERNEL_SHA)
    def test_source_is_original(self):
        self.assertEqual(KERNEL_SHA,'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
    def test_three_geometries(self):
        for mode in ('two_aux_root','two_aux_distinct','aux_and_principal'):
            with self.subTest(mode=mode):
                u,info=quiescent_seed(mode)
                self.assertEqual(len(u.agents),3)
                self.assertFalse(u.active_pairs())
                self.assertTrue(all(p not in u.wires for p in info['ports']))
                u.validate()
    def test_no_unknown_mode(self):
        with self.assertRaises(ValueError):quiescent_seed('unsupported')
    def test_partial_matching_count(self):
        self.assertEqual(len(SHAPES),232)
        self.assertEqual(len(set(SHAPES)),232)
    def test_original_seed_edges(self):
        u,_=quiescent_seed('two_aux_root')
        self.assertEqual(len(original_seed_edges(u)),2)
    def test_packet_creates_two_exact_contacts(self):
        u,info=quiescent_seed('two_aux_root')
        p=packet_contact(u,info['ports'],'gamma',('gamma','delta'),(),mode='two_aux_root')
        self.assertEqual(len(p['host_contacts']),2)
        self.assertEqual(p['packet_ids'],[4,5,6])
        self.assertEqual(len(u.agents),6)
    def test_malformed_packet_rejected(self):
        u,info=quiescent_seed('two_aux_root')
        for symbol in ('epsilon','bad'):
            with self.assertRaises(ValueError):packet_contact(u,info['ports'],symbol,('gamma','gamma'),(),mode='two_aux_root')
    def test_empty_helper_not_valid(self):
        u,info=quiescent_seed('two_aux_root')
        with self.assertRaises(ValueError):packet_contact(u,info['ports'],'gamma',('gamma',),(),mode='two_aux_root')

class AuxiliaryBoundaryTests(unittest.TestCase):
    def test_naked_aux_docking_no_native_activity(self):
        for symbol in SYMS:
            x=trial('two_aux_root',symbol,('gamma','gamma'),())
            self.assertTrue(x['valid'])
            self.assertEqual(x['native_rewrites'],0)
            self.assertFalse(x['contact_created_first_active_pair'])
    def test_direct_contact_not_natively_encoded(self):
        x=trial('two_aux_root','gamma',('gamma','gamma'),())
        self.assertTrue(x['root_readout_changed_by_host_contact'])
        self.assertFalse(x['root_readout_changed_by_native_rewrites'])
    def test_preexisting_helper_activity(self):
        x=trial('two_aux_root','gamma',('gamma','gamma'),((1,4),))
        self.assertTrue(x['packet_preactive'])
        self.assertEqual(x['native_rewrites'],1)
        self.assertFalse(x['contact_created_first_active_pair'])
    def test_packet_only_sham_runs_native(self):
        x=packet_only_control()
        self.assertEqual(x['native_rewrites_without_any_contact'],1)
        self.assertTrue(x['original_seed_edges_unchanged'])
        self.assertTrue(x['root_port_1_free'] and x['root_port_2_free'])
    def test_packet_only_sham_replay(self):
        self.assertEqual(replay_packet_only(packet_only_control()),1)
    def test_aux_root_agents_survive(self):
        for mode in ('two_aux_root','two_aux_distinct'):
            for symbol in SYMS:
                self.assertTrue(trial(mode,symbol,('gamma','gamma'),((1,4),))['original_agents_survive'])
    def test_original_edges_preserved(self):
        for mode in ('two_aux_root','two_aux_distinct'):
            for symbol in SYMS:
                x=trial(mode,symbol,('gamma','gamma'),((0,1),(2,3)))
                self.assertTrue(x['original_seed_edges_retained'])
    def test_splicing_aux_root_is_native(self):
        x=trial('two_aux_root','gamma',('gamma','gamma'),((0,1),(2,3)))
        self.assertEqual(x['native_rewrites'],1)
        self.assertTrue(x['fixed_ports_native_spliced_together'])
        self.assertFalse(x['fixed_two_contact_interface_free'])
    def test_splicing_delta_control_is_different(self):
        x=trial('two_aux_root','delta',('gamma','gamma'),((0,1),(2,3)))
        self.assertFalse(x['fixed_ports_native_spliced_together'])
    def test_splicing_distinct_agents(self):
        x=trial('two_aux_distinct','gamma',('gamma','gamma'),((0,1),(2,3)))
        self.assertTrue(x['fixed_ports_native_spliced_together'])
        self.assertTrue(x['original_agents_survive'])
    def test_splicing_is_irreversible_if_owners_survive(self):
        x=trial('two_aux_root','gamma',('gamma','gamma'),((0,1),(2,3)),trace=True)
        u=Universe.from_state(x['final_state'])
        self.assertEqual(u.wires[(1,1)],(1,2))
        self.assertEqual(u.active_pairs(),[])
    def test_dock_release_leaves_no_native_memory(self):
        x=trial('two_aux_root','gamma',('gamma','gamma'),((1,4),(2,3)))
        if x['valid'] and x['fixed_two_contact_interface_free']:
            self.assertTrue(x['original_seed_edges_unchanged'])
    def test_all_shape_contracts(self):
        self.assertEqual(len(SHAPES),232)
        for shape in SHAPES:
            ports=[a for pair in shape for a in pair]
            self.assertEqual(len(ports),len(set(ports)))
            self.assertTrue(all(0<=a<7 for a in ports))

class RepeatedTwoAuxControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=json.loads((ROOT/'g043_service_results.json').read_text())['repeated_two_aux_32']
    def test_thirty_two_pulses(self):
        self.assertEqual(self.result['pulses'],32)
    def test_native_activity_every_time(self):
        self.assertEqual(self.result['total_native_rewrites'],32)
    def test_native_rewrites_do_not_store_input(self):
        self.assertFalse(self.result['intrinsic_seed_memory_updated'])
    def test_same_two_ports_reused_without_rewire(self):
        self.assertTrue(self.result['same_two_physical_ports_reused'])
        self.assertTrue(all(s['fixed_contacts_return_free'] for s in self.result['stages']))
    def test_all_events_independently_replay(self):
        self.assertEqual(replay_repeated_two_aux(self.result),32)


class PrincipalBoundaryTests(unittest.TestCase):
    def test_mixed_contact_activates(self):
        x=trial('aux_and_principal','gamma',('gamma','gamma'),())
        self.assertTrue(x['contact_created_first_active_pair'])
        self.assertEqual(x['native_rewrites'],1)
    def test_mixed_contact_consumes_original(self):
        for symbol in SYMS:
            x=trial('aux_and_principal',symbol,('gamma','gamma'),())
            self.assertFalse(x['marker_original_principal_survived'])
            self.assertFalse(x['fixed_two_contact_interface_free'])
    def test_mixed_symbol_distinct(self):
        a=trial('aux_and_principal','gamma',('gamma','gamma'),())
        b=trial('aux_and_principal','delta',('gamma','gamma'),())
        self.assertNotEqual(a['root_readout'],b['root_readout'])
        self.assertTrue(a['root_readout_changed_by_native_rewrites'])
    def test_unchanged_root_survives(self):
        for symbol in SYMS:
            self.assertTrue(trial('aux_and_principal',symbol,('gamma','gamma'),())['root_survived'])

class ActiveClockControls(unittest.TestCase):
    def test_connected_nonquiescent_seed(self):
        u,_,_=active_seed()
        self.assertEqual(len(u.agents),4)
        self.assertEqual(u.active_pairs(),[(3,4)])
    def test_clock_reacts_without_input(self):
        a=active_counterfactual(None)
        self.assertEqual(a['native_rewrites'],1)
    def test_gamma_clock_independent(self):
        a=active_counterfactual('gamma')
        b=active_counterfactual(None)
        self.assertEqual(a['root_principal_readout'],b['root_principal_readout'])
    def test_delta_clock_independent(self):
        a=active_counterfactual('delta')
        b=active_counterfactual(None)
        self.assertEqual(a['root_principal_readout'],b['root_principal_readout'])
    def test_all_clock_branches_replay(self):
        c=active_controls()['cases']
        self.assertEqual(sum(replay_clock(v) for v in c.values()),5)

class EnumerationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results=json.loads((ROOT/'g043_service_results.json').read_text())
    def test_three_geometries_928_each(self):
        for x in self.results['summaries'].values():
            self.assertEqual(x['two_symbol_designs'],928)
    def test_complete_total(self):
        self.assertEqual(self.results['two_symbol_designs_total'],2784)
    def test_valid_900_per_geometry(self):
        self.assertTrue(all(x['valid_designs']==900 for x in self.results['summaries'].values()))
    def test_native_splice_36_per_aux_geometry(self):
        for name in ('two_aux_root','two_aux_distinct'):
            self.assertEqual(self.results['summaries'][name]['trials_natively_splicing_fixed_ports'],36)
    def test_aux_no_contact_activation(self):
        for name in ('two_aux_root','two_aux_distinct'):
            self.assertEqual(self.results['summaries'][name].get('contact_activated_trials',0),0)
    def test_aux_full_reusable_decoder_not_found(self):
        for s in self.results['summaries'].values():
            self.assertEqual(s.get('candidate_fixed_two_port_reusable_decoder',0),0)
    def test_mixed_principal_consumed_1800(self):
        self.assertEqual(self.results['summaries']['aux_and_principal']['trials_consuming_original_agent'],1800)
    def test_all_designs_use_fixed_symbol_geometry(self):
        self.assertEqual(self.results['helper_symbol_pairs'],4)
        self.assertEqual(self.results['partial_matching_shapes'],232)
    def test_witnesses_replay(self):
        self.assertGreater(sum(replay_witness(v) for v in self.results['witnesses'].values()),0)
    def test_clock_controls_flag_false_positive(self):
        self.assertTrue(self.results['nonquiescent_clock_control']['three_root_principal_readouts_identical'])
    def test_binary_service_not_claimed(self):
        self.assertFalse(self.results['full_reusable_native_interface_found'])

if __name__=='__main__':unittest.main()
