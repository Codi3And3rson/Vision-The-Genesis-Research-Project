"""G-040 finite cascade: fixed contacts, second-only release, native replay."""
import hashlib
import itertools
import json
import unittest
from pathlib import Path

from genesis_kernel import Universe, digest
from g036_selector import drain
from g016_port import token
from g040_cascade import (ROOT,KERNEL_SHA,SYMS,PACKET_HELPERS,PACKET_SHAPE,
    build,output_ports,observations,statuses,external_packet,run,truth,controls,
    second_stage_counterfactuals,release_screen,robustness,replay_stage)


class TestG040(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved=json.loads((ROOT/'g040_results.json').read_text())
        cls.t3=truth(3,trace=True)
        cls.t4=truth(4,trace=True)

    def test_kernel_pinned(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
        self.assertEqual(self.saved['kernel_sha256'],KERNEL_SHA)

    def test_inherited_120_modules_pinned(self):
        old=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
        self.assertEqual(old['count'],120)
        for rel,h in old['python_files'].items():
            with self.subTest(rel=rel):
                self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),h)

    def test_entire_g039_manifest_unchanged(self):
        old=json.loads((ROOT/'G039_FILE_MANIFEST.json').read_text())
        self.assertEqual(old['count'],387)
        for rel,h in old['files'].items():
            with self.subTest(rel=rel):
                self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),h)

    def test_initial_dormant_and_all_protected(self):
        for depth in range(3,10):
            with self.subTest(depth=depth):
                u,r=build(depth)
                self.assertFalse(u.active_pairs())
                self.assertEqual(list(statuses(u,r,depth).values()),['protected']*(depth-1))

    def test_first_contact_original_pinned(self):
        u,r=build(4)
        self.assertEqual(u.wires[(r['gate_2'],0)],(r['head'],1))
        self.assertEqual(u.wires[(r['gate_2'],1)],(r['anchor'],0))

    def test_next_gate_clock_topology(self):
        u,r=build(6)
        for i in range(3,7):
            with self.subTest(stage=i):
                self.assertEqual(u.wires[(r[f'gate_{i-1}'],2)],(r[f'clock_{i}'],0))
                self.assertEqual(u.wires[(r[f'clock_{i}'],2)],(r[f'gate_{i}'],0))
                self.assertEqual(u.agents[r[f'clock_{i}']],'delta')

    def test_receiver_lanes_distinct(self):
        u,r=build(6)
        ports=output_ports(r,6)
        self.assertEqual(len(ports),6)
        self.assertEqual(len({p[0] for p in ports}),5)
        self.assertTrue(all(p[0] in u.agents for p in ports))

    def test_second_gate_fixed_physical_agent(self):
        self.assertTrue(self.t3['fixed_stage_2_gate'])
        self.assertEqual({e['roles']['gate_2'] for e in self.t3['rows'].values()},{19})

    def test_third_gate_fixed_physical_agent(self):
        self.assertTrue(self.t3['fixed_stage_3_gate'])
        self.assertEqual(len({e['roles']['gate_3'] for e in self.t3['rows'].values()}),1)

    def test_third_gate_stays_protected_after_first(self):
        for row in self.t3['rows'].values():
            first=row['history'][0]
            self.assertEqual(first['post_native_gate_status']['3'],'protected')
            self.assertEqual(first['post_native_gate_status']['2'],'free')

    def test_gate_release_occurs_only_after_second_native_steps(self):
        for row in self.t3['rows'].values():
            second=row['history'][1]
            self.assertEqual(second['precontact_gate_status']['3'],'protected')
            self.assertEqual(second['after_host_contact_gate_status']['3'],'protected')
            self.assertEqual(second['post_native_gate_status']['3'],'free')
            self.assertGreater(second['native_rewrites'],0)

    def test_gate_release_causally_consumes_clock(self):
        for word,row in self.t3['rows'].items():
            clock=row['roles']['clock_3']
            ev=row['history'][1]['native_events']
            with self.subTest(word=word):
                self.assertTrue(any(clock in item['pair'] for item in ev))
                self.assertNotIn(clock,dict(row['history'][1]['states']['after_native']['agents']))

    def test_four_second_stage_words_unique(self):
        paired={key[:2]:row['history'][1]['readout_after'][:2] for key,row in self.t3['rows'].items()}
        self.assertEqual(len({json.dumps(v,sort_keys=True) for v in paired.values()}),4)

    def test_eight_three_input_terminal_codes_unique(self):
        self.assertTrue(self.t3['all_distinct'])
        self.assertEqual(self.t3['unique_terminal_codes'],8)

    def test_sixteen_four_input_terminal_codes_unique(self):
        self.assertTrue(self.t4['all_distinct'])
        self.assertEqual(self.t4['unique_terminal_codes'],16)

    def test_saved_five_through_nine_depth_counts(self):
        for depth in range(5,10):
            summary=self.saved[f'truth_{depth}_summary']
            self.assertEqual(summary['unique_terminal_codes'],2**depth)
            self.assertTrue(summary['all_distinct'])

    def test_five_and_six_recomputed(self):
        for depth in (5,6):
            t=truth(depth)
            with self.subTest(depth=depth):
                self.assertTrue(t['all_distinct'])
                self.assertTrue(t['all_staged_native_causality'])
                self.assertTrue(t['all_next_gates_released_by_native'])
                self.assertEqual(t['unique_terminal_codes'],2**depth)

    def test_seven_through_nine_recomputed(self):
        for depth in (7,8,9):
            t=truth(depth)
            with self.subTest(depth=depth):
                self.assertEqual({k:v for k,v in t.items() if k!='rows'},self.saved[f'truth_{depth}_summary'])

    def test_all_native_causes_own_lane(self):
        self.assertTrue(self.t3['all_staged_native_causality'])
        self.assertTrue(self.t4['all_staged_native_causality'])

    def test_no_host_direct_readout_edits(self):
        for row in self.t4['rows'].values():
            for stage in row['history']:
                self.assertEqual(observations(Universe.from_state(stage['states']['contacted']),row['roles'],4),
                                 stage['readout_before'])

    def test_new_gate_not_activated_until_prior_input(self):
        for row in self.t4['rows'].values():
            for stage in row['history'][:-1]:
                self.assertFalse(stage['initially_released_next'])
                self.assertTrue(stage['native_released_next'])

    def test_no_overwrite_of_preceding_lanes(self):
        for row in self.t4['rows'].values():
            for stage in row['history']:
                self.assertTrue(stage['earlier_lanes_preserved'])

    def test_receivers_survive_and_all_stages_quiescent(self):
        self.assertTrue(self.t3['all_quiescent_and_receivers_survive'])
        self.assertTrue(self.t4['all_quiescent_and_receivers_survive'])
        for row in self.t4['rows'].values():
            for stage in row['history']:
                self.assertFalse(Universe.from_state(stage['states']['after_native']).active_pairs())

    def test_each_saved_native_event_replays_exactly(self):
        for word,row in self.t4['rows'].items():
            for stage in row['history']:
                with self.subTest(word=word,stage=stage['stage']):
                    self.assertTrue(replay_stage(stage['states']['contacted'],stage['native_events'],
                                                 stage['states']['after_native']))

    def test_recorded_states_hash_match(self):
        for row in self.t4['rows'].values():
            self.assertEqual(row['final_hash'],digest(row['final_state']))
            for stage in row['history']:
                self.assertEqual(stage['after_hash'],digest(stage['states']['after_native']))

    def test_native_replay_detects_tampering(self):
        stage=next(iter(self.t3['rows'].values()))['history'][1]
        mutated=json.loads(json.dumps(stage['native_events']))
        mutated[0]['hash']='0'*64
        with self.assertRaises(AssertionError):
            replay_stage(stage['states']['contacted'],mutated,stage['states']['after_native'])

    def test_packet_same_geometry_for_binary_bits(self):
        self.assertEqual(PACKET_HELPERS,('gamma','delta'))
        self.assertEqual(PACKET_SHAPE,((0,5),(1,2)))
        for row in self.t3['rows'].values():
            for stage in row['history'][1:]:
                self.assertEqual(len(stage['packet_ids']),3)
                self.assertEqual(stage['contact_type'],'fixed_physical_gate')

    def test_packet_dormant_before_contact(self):
        u,r=build(3)
        u.agents[r['payload']]='gamma'
        u.connect((r['input_carrier'],0),(r['head'],0))
        drain(u)
        self.assertFalse(u.active_pairs())
        external_packet(u,r['gate_2'],'delta')
        self.assertTrue(u.active_pairs())

    def test_packet_refuses_protected_port(self):
        u,r=build(3)
        with self.assertRaises(AssertionError):
            external_packet(u,r['gate_3'],'gamma')

    def test_second_stage_sham_does_not_release_gate(self):
        c=self.saved['second_stage_counterfactuals']['counts']
        self.assertEqual(c['sham_trials'],4)
        self.assertEqual(c['sham_third_gate_remained_protected'],4)
        self.assertEqual(c['sham_native_rewrites'],0)

    def test_second_stage_decoy_computes_but_does_not_release(self):
        c=self.saved['second_stage_counterfactuals']['counts']
        self.assertEqual(c['decoy_trials'],4)
        self.assertEqual(c['decoy_third_gate_remained_protected'],4)
        self.assertGreater(c['decoy_native_rewrites'],0)

    def test_second_stage_controls_recomputed(self):
        self.assertEqual(second_stage_counterfactuals(),self.saved['second_stage_counterfactuals'])

    def test_terminal_sham_last_and_decoy_last_leave_receiver(self):
        for mode in ('sham_last','decoy_last'):
            c=self.saved['controls'][mode]
            self.assertEqual(c['words'],16)
            self.assertEqual(c['receiver_unchanged'],16)
            self.assertEqual(c['native_rewrites_last']==0,mode=='sham_last')

    def test_terminal_controls_recomputed(self):
        self.assertEqual(controls(4),self.saved['controls'])

    def test_search_design_family_counts(self):
        c=self.saved['gate_release_screen']['counts']
        self.assertEqual(c['enumerated'],24864)
        self.assertEqual(c['precontact_active_skipped'],2432)
        self.assertEqual(c['all_four_native_releases_and_stage2_causal'],12)
        self.assertEqual(c['also_four_distinct'],12)

    def test_selected_design_in_exhaustive_family(self):
        x=self.saved['gate_release_screen']['witnesses']
        self.assertTrue(any(e['clock_symbol']=='delta' and e['next_gate_symbol']=='gamma'
                            and e['clock_gate_link_port']==2 and e['helper_symbols']==['gamma','delta']
                            and e['packet_shape']==[[0,5],[1,2]] for e in x))

    def test_search_recomputed(self):
        self.assertEqual(release_screen(),self.saved['gate_release_screen'])

    def test_schedule_and_relabel_recomputed(self):
        x=robustness()
        self.assertEqual(x,self.saved['schedule_relabel_robustness'])
        self.assertEqual(x['counts']['conditions'],58)
        self.assertEqual(x['counts']['passed'],58)

    def test_saved_full_native_histories_identical(self):
        self.assertEqual(self.saved['truth_3'],self.t3)
        self.assertEqual(self.saved['truth_4'],self.t4)

    def test_no_autonomy_claim_in_provenance(self):
        x=self.saved['scientific_limits']
        self.assertTrue(x['finite_initial_circuit_increases_with_maximum_word_length'])
        self.assertTrue(x['no_native_packet_manufacture_or_external_contact'])
        self.assertTrue(x['no_spontaneous_regeneration_or_autonomous_communication'])
        self.assertTrue(x['outputs_are_distributed_and_some_principal_locked'])


if __name__=='__main__':
    unittest.main()
