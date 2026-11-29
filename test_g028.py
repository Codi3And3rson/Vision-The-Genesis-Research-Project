"""G-028 causality, finite-family limits, and repeatable event-history tests."""
import hashlib
import json
import unittest
from pathlib import Path

from genesis_kernel import Universe
from genesis_explorer import random_net
from g016_port import token
from g019_invariants import port_class
from g027_decoder import arm, qualifying
from g028_handoff import (retained, first_states, common_gate_records,
                          second_trial, screen_gate, replay_second,
                          verify_exhibit)

HERE=Path(__file__).resolve().parent

class G028Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((HERE/'g028_results.json').read_text())
        cls.witnesses=retained()
        cls.selected=json.loads((HERE/'g027_results.json').read_text())['selected']
        cls.stages=first_states(cls.selected)
        cls.exhibit=cls.data['exhibit']

    def test_01_retained_witnesses(self):
        self.assertEqual(len(self.witnesses),6)

    def test_02_first_stage_causal_binary_decoder(self):
        self.assertTrue(qualifying(self.stages['gamma'],self.stages['delta']))

    def test_03_initial_quiescent(self):
        self.assertFalse(Universe.from_state(self.selected['initial_state']).active_pairs())

    def test_04_selected_has_three_fixed_followup_gates(self):
        self.assertEqual([x['gate'] for x in common_gate_records(self.selected,self.stages)], [6,8,10])

    def test_05_shared_initial_gate_candidates_preexposed(self):
        report=self.data['screen']
        self.assertEqual(report['totals']['persistent_gates'],14)
        self.assertEqual(report['totals']['newly_free_persistent_gates'],0)

    def test_06_numeric_id_collision_excluded(self):
        report=self.data['screen']
        generated=[g for x in report['witnesses'] for g in x['gates'] if not g['persistent_original_node']]
        self.assertEqual(len(generated),1)
        self.assertTrue(generated[0]['postbranch_same_numeric_id_only'])
        self.assertEqual(generated[0]['gate'],12)

    def test_07_numeric_id_provenance_differs_across_branches(self):
        c=self.witnesses[2]
        self.assertNotIn(12,Universe.from_state(c['initial_state']).agents)
        a,b=[arm(c,s) for s in ('gamma','delta')]
        self.assertEqual(a['rules'][0],'gamma-delta')
        self.assertEqual(b['rules'][0],'delta-delta')
        self.assertEqual(b['rules'][1],'gamma-delta')

    def test_08_finite_family_search_size(self):
        totals=self.data['screen']['totals']
        self.assertEqual(totals['persist_packet_designs'],96264)
        self.assertEqual(totals['numeric_only_packet_designs'],6876)

    def test_09_controls_count_all_four_words(self):
        self.assertEqual(len(self.exhibit['cases']['10']['outcomes']),4)
        self.assertEqual(set(self.exhibit['cases']['10']['outcomes']),{'gg','gd','dg','dd'})

    def test_10_second_packet_does_not_modify_output_directly(self):
        for gate in self.exhibit['cases'].values():
            for a in gate['outcomes'].values():
                u=Universe.from_state(a['attached_state'])
                self.assertEqual(token(u,(a['receiver_id'],1)),a['before'])

    def test_11_second_packet_uses_native_rewrites_only(self):
        for gate in self.exhibit['cases'].values():
            for a in gate['outcomes'].values():
                self.assertEqual(len(a['events']),a['native_rewrites'])
                self.assertGreater(a['native_rewrites'],0)

    def test_12_all_archived_histories_replay(self):
        self.assertEqual(verify_exhibit(self.exhibit),23)

    def test_13_no_second_contact_has_zero_rewrites(self):
        for gate in self.exhibit['cases'].values():
            for a in gate['no_second_contact'].values():
                self.assertEqual(a['native_rewrites'],0)
                self.assertEqual(replay_second(a),0)

    def test_14_gate_eight_does_not_transmit_second_input(self):
        rows=self.exhibit['cases']['8']['outcomes']
        self.assertTrue(all(not a['changed'] for a in rows.values()))
        self.assertTrue(all(a['mutable'] for a in rows.values()))

    def test_15_gate_ten_has_branch_specific_lock(self):
        rows=self.exhibit['cases']['10']['outcomes']
        self.assertTrue(rows['gg']['changed'] and rows['gg']['mutable'])
        self.assertTrue(rows['gd']['changed'] and not rows['gd']['mutable'])
        self.assertFalse(rows['dg']['changed'])
        self.assertFalse(rows['dd']['changed'])

    def test_16_zero_all_four_decoded_mutable(self):
        self.assertIs(self.data['screen']['bounded_fixed_second_gate_handoff_found'],False)
        self.assertEqual(self.data['screen']['totals'].get('persist_four_arm_decoded_and_mutable',0),0)
        self.assertEqual(self.data['screen']['totals'].get('numeric_only_four_arm_decoded_and_mutable',0),0)

    def test_17_fixed_packet_family_recomputes_one_gate(self):
        actual=screen_gate(self.selected,self.stages,10)
        expected=next(x for x in self.data['screen']['witnesses'][1]['gates'] if x['gate']==10)
        self.assertEqual(actual['counts'],expected['counts'])

    def test_18_single_second_gate_not_selected_dynamically(self):
        for gate in (8,10):
            for a in ('gamma','delta'):
                for b in ('gamma','delta'):
                    x=self.exhibit['cases'][str(gate)]['outcomes'][a[0]+b[0]]
                    self.assertEqual(x['gate_id'],gate)
                    self.assertEqual(x['input_symbol'],b)

    def test_19_founding_laws_preserved(self):
        expect={'genesis_kernel.py':'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2',
                'genesis_explorer.py':'fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'}
        for name,sha in expect.items():
            self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),sha)

    def test_20_native_rewrite_preserves_existing_free_principal(self):
        checks=0
        for seed in range(64):
            u=random_net(928000+seed,n_agents=12,capacity=256,fuel=120,open_probability=.25)
            for _ in range(18):
                ps=u.active_pairs()
                if not ps:break
                before={n for n in u.agents if (n,0) not in u.wires}
                u.rewrite(*ps[0])
                for n in before & u.agents.keys():
                    self.assertNotIn((n,0),u.wires)
                    checks+=1
        self.assertGreater(checks,20)

    def test_21_first_branches_stay_quiescent_without_second_input(self):
        for s in ('gamma','delta'):
            u=Universe.from_state(self.stages[s]['final_state'])
            self.assertFalse(u.active_pairs())

if __name__=='__main__':unittest.main()
