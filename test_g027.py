"""G-027 falsifiable tests: mutable one-use binary decoding, not reusable channel."""
import hashlib
import itertools
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g027_decoder import arm, qualifying, random_candidate, robustness, screen, selected_results, verify_history
from g027_sequence import basic_second_control, preencoded_baseline, second_shape_search

ROOT=Path(__file__).resolve().parent

class G027Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'g027_results.json').read_text())
        cls.seq=json.loads((ROOT/'g027_sequence_results.json').read_text())
        cls.w=cls.data['selected']
        cls.a=cls.data['selected_arms']

    def test_01_archived_exploration_counts(self):
        self.assertEqual([x['attempts'] for x in self.data['cohorts']],[160000,100000,100000])
        self.assertEqual([x['counts']['distinct_mutable'] for x in self.data['cohorts']],[2,1,4])

    def test_02_selected_can_replay_gamma(self):
        self.assertEqual(verify_history(self.a['gamma']),3)

    def test_03_selected_can_replay_delta(self):
        self.assertEqual(verify_history(self.a['delta']),6)

    def test_04_selected_outputs_intrinsic_symbols(self):
        self.assertEqual(self.a['gamma']['after']['symbol'],'gamma')
        self.assertEqual(self.a['delta']['after']['symbol'],'delta')
        self.assertNotEqual(self.a['gamma']['after'],self.a['delta']['after'])

    def test_05_receiver_output_mutable_in_both_arms(self):
        self.assertTrue(qualifying(self.a['gamma'],self.a['delta']))
        self.assertTrue(self.a['gamma']['receiver_mutable'])
        self.assertTrue(self.a['delta']['receiver_mutable'])
        self.assertTrue(self.a['gamma']['receiver_survives'] and self.a['delta']['receiver_survives'])

    def test_06_initial_base_quiescent(self):
        w=Universe.from_state(self.w['initial_state'])
        self.assertFalse(w.active_pairs())

    def test_07_no_contact_gamma_is_inactive(self):
        self.assertEqual(self.a['no_contact_gamma']['native_rewrites'],0)
        self.assertEqual(verify_history(self.a['no_contact_gamma']),0)

    def test_08_no_contact_delta_is_inactive(self):
        self.assertEqual(self.a['no_contact_delta']['native_rewrites'],0)
        self.assertEqual(verify_history(self.a['no_contact_delta']),0)

    def test_09_cut_gamma_breaks_transmission(self):
        self.assertEqual(self.a['cut_gamma']['after']['status'],'free')
        self.assertEqual(verify_history(self.a['cut_gamma']),3)

    def test_10_cut_delta_breaks_transmission(self):
        self.assertEqual(self.a['cut_delta']['after']['status'],'free')
        self.assertEqual(verify_history(self.a['cut_delta']),6)

    def test_11_input_attachment_does_not_touch_receiver(self):
        for symbol in ('gamma','delta'):
            a=self.a[symbol]
            w=Universe.from_state(a['attached_state'])
            self.assertEqual(token(w,(a['receiver_id'],1)),a['before'])

    def test_12_initial_graph_same_in_both_arms(self):
        self.assertEqual(self.a['gamma']['initial_state'],self.a['delta']['initial_state'])

    def test_13_only_packet_symbol_differs_at_preparation(self):
        a,b=self.a['gamma']['prepared_state'],self.a['delta']['prepared_state']
        self.assertEqual(a['wires'],b['wires'])
        self.assertEqual([(n,s) for n,s in a['agents'] if n!=self.a['gamma']['packet_id']],
                         [(n,s) for n,s in b['agents'] if n!=self.a['delta']['packet_id']])

    def test_14_mutable_means_auxiliary_not_principal(self):
        for s in ('gamma','delta'):
            self.assertIn(self.a[s]['after']['peer_port'],(1,2))

    def test_15_all_native_histories_replayed(self):
        self.assertEqual(sum(verify_history(x) for x in self.a.values()),18)

    def test_16_relabel_and_scheduler_robustness(self):
        for x in self.data['selected_robustness']:
            self.assertEqual((x['passed'],x['total']),(64,64))

    def test_17_scheduler_checks_are_executable(self):
        for mode in ('min','max','random'):
            for s in ('gamma','delta'):
                r=arm(self.w,s,scheduler=mode,schedule_seed=9,relabel_seed=9)
                self.assertEqual(r['after'],self.a[s]['after'])

    def test_18_causal_target_true_across_all_recorded_witnesses(self):
        for cohort in self.data['cohorts']:
            for w in cohort['witnesses']:
                self.assertTrue(qualifying(arm(w,'gamma'),arm(w,'delta')))

    def test_19_second_packet_controls_are_recomputed(self):
        for i,w in enumerate(self.data['cohorts'][0]['witnesses']):
            self.assertEqual(basic_second_control(w),self.seq['receiver_relative_second_packet'][str(i)])

    def test_20_second_packet_shape_family_unmet(self):
        for item in self.seq['three_agent_packet_shape_screen'].values():
            self.assertEqual(item.get('all_four_changed_mutable',0),0)
            self.assertEqual(item['packet_designs'],6876)

    def test_21_preencoded_ladder_does_not_decode_all_words(self):
        x=preencoded_baseline()
        self.assertEqual(x,self.seq['G024_two_message_baseline'])
        self.assertEqual([z['success_count'] for z in x],[1,1,1,1])

    def test_22_provenance_founding_kernel_hash(self):
        declared=dict((fname,h) for h,fname in (line.split('  ',1) for line in (ROOT/'ORIGINAL_KERNEL_HASHES.txt').read_text().strip().splitlines()))
        for fname in ('genesis_kernel.py','genesis_explorer.py'):
            self.assertEqual(hashlib.sha256((ROOT/fname).read_bytes()).hexdigest(),declared[fname])

    def test_23_primary_goal_recorded_as_unmet(self):
        self.assertIs(self.data['primary_goal_met'],False)
        self.assertIs(self.data['one_use_mutable_decoder_found'],True)

    def test_24_rng_sample_prefix_is_repeatable(self):
        self.assertEqual(screen(270027,48),screen(270027,48))

    def test_25_causal_controls_preserve_input_variation(self):
        for sym in ('gamma','delta'):
            c=self.a['no_contact_'+sym]
            self.assertEqual(c['after'],self.a[sym]['before'])
            self.assertNotEqual(c['after'],self.a[sym]['after'])

if __name__=='__main__':unittest.main()
