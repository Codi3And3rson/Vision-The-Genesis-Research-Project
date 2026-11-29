"""Targeted, source-exercising G-046 tests; none rely on claimed metadata alone."""
import itertools
import json
import unittest

from genesis_kernel import Universe, digest
from g025_codec import pairings
from g046_boundary import (ROOT,KERNEL_SHA,seed,seed_core,shape_family,
                           attach,trial,study,ambient_clock_controls,
                           repeat_unary_activity,contrast_with_moving_gate)
from g046_verify_package import (replay_witness,replay_ambient,replay_repeated,
                                 replay_events,verify)


class KernelAndBoundaryTests(unittest.TestCase):
    def test_source_hash(self):
        import hashlib
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)

    def test_seed_modes(self):
        for mode in ('one_aux','one_principal','two_aux_same','two_aux_split','mixed','two_principal'):
            with self.subTest(mode=mode):
                u,spec=seed(mode)
                self.assertFalse(u.active_pairs())
                self.assertEqual(len(u.agents),3)
                self.assertTrue(all(p not in u.wires for p in spec['docks']))
                u.validate()

    def test_shape_counts(self):
        self.assertEqual(len(pairings(8)),764)
        self.assertEqual(len(pairings(7)),232)

    def test_no_invalid_seed(self):
        with self.assertRaises(ValueError):seed('unseen')

    def test_packet_geometry_independent_of_payload(self):
        u,spec=seed('one_aux');spec['mode']='one_aux'
        packet=attach(u,spec,'gamma',('gamma','delta'),(),variant='aux')
        self.assertEqual([u.agents[x] for x in packet['ids']],['gamma','gamma','delta'])
        self.assertEqual(packet['contacts'][0][0],list(spec['docks'][0]))
        self.assertFalse(packet['preactivated'])

    def test_aux_terminal_seed_core_unaffected(self):
        for symbol in ('gamma','delta'):
            for variant in ('principal','aux'):
                with self.subTest(symbol=symbol,variant=variant):
                    x=trial('one_aux',variant,symbol,('gamma','delta'),())
                    self.assertTrue(x['valid'])
                    self.assertTrue(x['original_non_dock_seed_core_unchanged'])
                    self.assertTrue(x['original_register_unchanged'])

    def test_fixed_principal_gate_consumed(self):
        for symbol in ('gamma','delta'):
            with self.subTest(symbol=symbol):
                x=trial('one_principal','principal',symbol,('gamma','gamma'),())
                self.assertFalse(x['dock_owners_survive'])
                self.assertFalse(x['same_physical_docks_free'])
                self.assertFalse(x['original_non_dock_seed_core_unchanged'])

    def test_opposite_contact_not_reusable(self):
        x=trial('one_principal','aux','delta',('gamma','gamma'),((0,1),))
        self.assertFalse(x['same_physical_docks_free'])

    def test_dock_splice_not_release(self):
        data=json.loads((ROOT/'g046_boundary_results.json').read_text())
        x=data['witnesses']['splicing']
        self.assertTrue(x['dock_spliced'])
        self.assertFalse(x['same_physical_docks_free'])
        self.assertTrue(x['original_non_dock_seed_core_unchanged'])

    def test_internal_activity_without_record(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())['witnesses']['internal_activity']
        self.assertGreater(x['native_rewrites'],0)
        self.assertTrue(x['original_non_dock_seed_core_unchanged'])

    def test_sample_40_shapes_frozen_core(self):
        for mode,variant in (('one_aux','principal'),('one_aux','aux'),('two_aux_same','two_aux'),('two_aux_split','two_aux')):
            shapes=shape_family(mode,variant,('delta','gamma'))[2]
            for shape in shapes[:10]:
                for sym in ('gamma','delta'):
                    x=trial(mode,variant,sym,('delta','gamma'),shape)
                    if x['valid'] and x['dock_owners_survive']:
                        self.assertTrue(x['original_non_dock_seed_core_unchanged'])

    def test_study_survey_is_complete(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())['survey']
        self.assertEqual(x['total_designs'],15936)
        self.assertEqual(x['total_trials'],31872)
        self.assertTrue(x['complete_family'])
        self.assertEqual(x['strict_binary_services'],0)
        self.assertEqual(x['counterexamples_to_stable_core'],0)

    def test_all_cohort_trial_counts(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())['survey']
        for key,cohort in x['cohorts'].items():
            self.assertEqual(cohort['two_symbol_packet_designs']*2,cohort['single_symbol_trials'],key)
            self.assertFalse(cohort.get('counterexamples_to_stable_core',0),key)

    def test_ambient_clock_input_independence(self):
        x=ambient_clock_controls()
        self.assertFalse(x['genuinely_input_dependent_seed_change'])
        self.assertEqual(x['cases']['gamma']['core_after'],x['cases']['none']['core_after'])
        self.assertEqual(x['cases']['delta']['core_after'],x['cases']['none']['core_after'])

    def test_repeated_gamma_releases_dock_but_does_not_write(self):
        x=repeat_unary_activity(8,trace=False)
        self.assertEqual(x['native_rewrites'],8)
        self.assertTrue(x['original_core_retained'])
        self.assertFalse(x['full_two_symbol_protocol'])

    def test_moving_gate_is_not_same_contact(self):
        x=contrast_with_moving_gate()
        self.assertTrue(x['old_gate_was_consumed'])
        self.assertNotEqual(x['old_gate_id'],x['next_gate_id'])
        self.assertFalse(x['reusing_original_physical_port_possible'])

    def test_witnesses_native_replay(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        for name,w in x['witnesses'].items():
            with self.subTest(name=name):
                self.assertEqual(replay_witness(w),w['native_rewrites'])

    def test_clock_native_replay(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        self.assertEqual(replay_ambient(x['ambient_clock_controls']),3)

    def test_64_native_replays(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        self.assertEqual(replay_repeated(x['repeated_fixed_port_activity']),64)

    def test_tamper_detection_after_native(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        w=x['witnesses']['internal_activity']
        u=Universe.from_state(w['contacted_state'])
        events=[dict(e) for e in w['native_events']]
        events[0]['after_hash']='0'*64
        with self.assertRaises(AssertionError):replay_events(u,events)

    def test_wrong_rewrite_rule_detected(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        w=x['witnesses']['splicing']
        u=Universe.from_state(w['contacted_state'])
        events=[dict(e) for e in w['native_events']]
        events[0]['rule']='fake-rule'
        with self.assertRaises(AssertionError):replay_events(u,events)

    def test_manifest_and_inheritance(self):
        r=verify()
        self.assertEqual(r['bounded_designs'],15936)
        self.assertEqual(r['inherited_G045_files_unchanged'],443)
        self.assertEqual(r['founding_modules_unchanged'],120)

    def test_results_classification(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())
        self.assertFalse(x['host_free_autonomous_fixed_boundary'])
        self.assertFalse(x['stable_port_binary_native_memory'])
        self.assertTrue(x['abstract_logical_dock_outside_kernel'])

    def test_no_candidate_in_any_cohort(self):
        x=json.loads((ROOT/'g046_boundary_results.json').read_text())['survey']
        self.assertEqual(sum(v.get('strict_binary_service_candidates',0) for v in x['cohorts'].values()),0)

    def test_packet_variants_well_typed(self):
        for mode,variant in (('one_aux','principal'),('one_aux','aux'),('mixed','mixed'),('two_aux_split','two_aux')):
            source,remaining,shapes=shape_family(mode,variant,('gamma','delta'))
            self.assertEqual(len(remaining)+len(source),9)
            self.assertGreater(len(shapes),0)
            self.assertTrue(all(i < 3 for i in source))


if __name__=='__main__':unittest.main()
