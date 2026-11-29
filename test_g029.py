"""G-029 controls, branch-independent release, fixed-dock handoff, and replay."""
from __future__ import annotations
import hashlib,itertools,json,unittest
from pathlib import Path
from genesis_kernel import Universe
from g016_port import token
from g027_decoder import arm
from g029_release import (DOCK,construct,available_dock,first,two_messages,
  followup_targets,replay_archive,run_report,robustness,retained,survey)

HERE=Path(__file__).resolve().parent
class G029Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((HERE/'g029_results.json').read_text())
        cls.candidates=retained()
        cls.example=cls.candidates[1]

    def test_01_six_baseline_decoders(self):
        self.assertEqual(len(self.candidates),6)

    def test_02_initial_world_quiescent(self):
        for c in self.candidates:
            u,_,_=construct(c)
            self.assertFalse(u.active_pairs())

    def test_03_initial_second_gate_protected(self):
        for c in self.candidates:
            u,loc,roles=construct(c)
            self.assertIn((roles['next_gate'],0),u.wires)
            self.assertEqual(available_dock(u,loc),[roles['head']])

    def test_04_both_binary_inputs_decode_in_all_witnesses(self):
        for c in self.candidates:
            x,y=[first(c,s) for s in ('gamma','delta')]
            self.assertTrue(x['changed'] and y['changed'])
            self.assertNotEqual(x['after'],y['after'])

    def test_05_baseline_outputs_unchanged(self):
        for c in self.candidates:
            for s in ('gamma','delta'):
                self.assertEqual(first(c,s)['after'],arm(c,s)['after'])

    def test_06_same_preexisting_next_gate_survives(self):
        for c in self.candidates:
            a=first(c,'gamma');b=first(c,'delta')
            self.assertEqual(a['roles']['next_gate'],b['roles']['next_gate'])
            self.assertTrue(a['same_successor_survives'] and b['same_successor_survives'])

    def test_07_both_gates_release_natively(self):
        for c in self.candidates:
            for s in ('gamma','delta'):
                x=first(c,s)
                self.assertTrue(x['released'] and x['caps_consumed'] and x['quiescent'])
                self.assertTrue(x['unique_dock'])

    def test_08_receiver_persists_mutable(self):
        for c in self.candidates:
            for s in ('gamma','delta'):
                x=first(c,s)
                self.assertTrue(x['receiver_survives'] and x['receiver_mutable'])

    def test_09_first_native_event_is_common_carrier_annihilation(self):
        for c in self.candidates:
            for s in ('gamma','delta'):
                self.assertEqual(first(c,s)['rules'][0],'gamma-gamma')

    def test_10_no_contact_no_release_or_decode(self):
        for s in ('gamma','delta'):
            x=first(self.example,s,contact=False)
            self.assertFalse(x['changed'] or x['released'])
            self.assertEqual(x['native_rewrites'],0)

    def test_11_release_cut_preserves_decoding(self):
        for s in ('gamma','delta'):
            x=first(self.example,s,cut='release')
            self.assertTrue(x['changed'] and x['receiver_mutable'])
            self.assertFalse(x['released'])
            self.assertEqual(x['after'],first(self.example,s)['after'])

    def test_12_delivery_cut_preserves_release(self):
        for s in ('gamma','delta'):
            x=first(self.example,s,cut='decode')
            self.assertFalse(x['changed'])
            self.assertTrue(x['released'] and x['caps_consumed'])

    def test_13_host_contact_cannot_directly_modify_receiver(self):
        for x in self.data['archive']['first_controls'].values():
            u=Universe.from_state(x['attached_state'])
            self.assertEqual(token(u,(x['roles']['receiver'],1)),x['before'])

    def test_14_two_input_words_all_four_run_at_same_dock(self):
        c=self.example; target=10
        for a,b in itertools.product(('gamma','delta'),repeat=2):
            x=two_messages(c,a,b,target)
            self.assertEqual(x['word'],a[0]+b[0])
            self.assertGreater(x['second_native_rewrites'],0)
            self.assertTrue(x['first']['released'])

    def test_15_followup_four_word_screen(self):
        s=self.data['survey']
        self.assertEqual(s['second_target_count'],14)
        self.assertEqual(sum(len(t['four_words']) for t in s['second_targets']),56)

    def test_16_no_full_binary_handoff(self):
        self.assertEqual(self.data['survey']['full_two_message_handoffs'],0)
        self.assertEqual(self.data['survey']['target_second_change_distribution'],{'0':11,'2':3})

    def test_17_no_host_selected_gate_at_round_two(self):
        x=two_messages(self.example,'gamma','delta',10,trace=True)
        self.assertEqual(x['first_second_dock'],x['first']['roles']['next_gate'])
        self.assertNotEqual(x['first_second_dock'],10)

    def test_18_dock_has_one_exposed_gate_before_each_input(self):
        c=self.example
        u,p,r=construct(c,second_target=10)
        self.assertEqual(available_dock(u,p),[r['head']])
        for s in ('gamma','delta'):
            x=two_messages(c,s,'gamma',10,trace=True)
            self.assertEqual(x['first']['roles']['next_gate'],x['first_second_dock'])

    def test_19_relabel_robustness(self):
        c=self.example
        ref={s:first(c,s)['after'] for s in ('gamma','delta')}
        for seed in range(16):
            for s in ('gamma','delta'):
                x=first(c,s,relabel_seed=seed)
                self.assertEqual(x['after'],ref[s]);self.assertTrue(x['released'])

    def test_20_scheduler_robustness(self):
        c=self.example
        ref={s:first(c,s)['after'] for s in ('gamma','delta')}
        for policy in ('min','max','random'):
            for seed in range(6):
                for s in ('gamma','delta'):
                    x=first(c,s,scheduler=policy,schedule_seed=seed)
                    self.assertEqual(x['after'],ref[s]);self.assertTrue(x['released'])

    def test_21_replay_all_archived_worlds(self):
        self.assertEqual(replay_archive(self.data['archive']),self.data['archived_rewrites_verified'])

    def test_22_independent_survey_recompute(self):
        self.assertEqual(survey(),self.data['survey'])

    def test_23_robustness_recomputed(self):
        self.assertEqual(robustness(4,2),{'relabels':24,'relabel_total':24,'schedulers':36,'scheduler_total':36})

    def test_24_original_foundation_hashes(self):
        known={'genesis_kernel.py':'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2',
               'genesis_explorer.py':'fb63e7c3ba09278b194533b04f13e8c56ae4d2800261e865f740bea7a6e35749'}
        for path,sha in known.items():
            self.assertEqual(hashlib.sha256((HERE/path).read_bytes()).hexdigest(),sha)

if __name__=='__main__':unittest.main()
