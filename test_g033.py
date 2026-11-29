"""G-033 regression tests: downstream causal cuts, dual-path structure, and replay."""
import json
import hashlib
import unittest
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g033_factoring import (checkpoint,resume,cut_map,shared_necessity,
                            dual_swap_survey,selected_robustness,replay_one)
from g032_junction import instantiate

HERE=Path(__file__).resolve().parent

class G033Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((HERE/'g033_results.json').read_text())
        cls.witness=cls.report['double_swap_holdout']['mutable_common_release_examples'][0]

    def test_foundation_unchanged(self):
        self.assertEqual(hashlib.sha256((HERE/'genesis_kernel.py').read_bytes()).hexdigest(),
                         self.report['founding_kernel_sha256'])

    def test_checkpoint_exists_both_inputs(self):
        for s in ('gamma','delta'):
            with self.subTest(s=s):
                cp=checkpoint(s)
                self.assertIsNotNone(cp)
                self.assertGreater(cp['step'],0)
                self.assertEqual(digest(cp['state']),cp['checkpoint_hash'])
                self.assertNotEqual(token(Universe.from_state(cp['state']),(cp['roles']['receiver'],2)),cp['before'])

    def test_same_receiver(self):
        for s in ('gamma','delta'):
            cp=checkpoint(s)
            self.assertTrue(resume(cp)['receiver_survives'])

    def test_controls_release(self):
        for s in ('gamma','delta'):
            self.assertTrue(resume(checkpoint(s))['released'])

    def test_receiver_output_not_necessary(self):
        for s in ('gamma','delta'):
            cp=checkpoint(s)
            self.assertTrue(resume(cp,cut=(cp['roles']['receiver'],2))['released'])

    def test_cap_a_necessary(self):
        for s in ('gamma','delta'):
            cp=checkpoint(s)
            self.assertFalse(resume(cp,cut=(cp['roles']['cap_a'],0))['released'])

    def test_cap_b_necessary(self):
        for s in ('gamma','delta'):
            cp=checkpoint(s)
            self.assertFalse(resume(cp,cut=(cp['roles']['cap_b'],0))['released'])

    def test_all_edges_examined(self):
        for s in ('gamma','delta'):
            x=cut_map(s)
            u=Universe.from_state(x['checkpoint']['state'])
            self.assertEqual(x['edge_count'],len(u.wires)//2)
            self.assertEqual(x['edge_count'],16)

    def test_critical_cuts_differ_between_branches(self):
        self.assertEqual(cut_map('gamma')['critical_count'],4)
        self.assertEqual(cut_map('delta')['critical_count'],2)

    def test_shared_structural_junction(self):
        x=cut_map('gamma');y=cut_map('delta')
        self.assertEqual(shared_necessity(x,y),['cap_a:0','cap_b:0'])

    def test_native_replay_from_attached(self):
        for s in ('gamma','delta'):
            n,m=replay_one(self.report['cut_maps'][s])
            self.assertGreater(n,0)
            self.assertEqual(m,16)

    def test_mutable_candidate_exact_start(self):
        u=Universe.from_state(self.witness['initial_state'])
        self.assertEqual(len(u.agents),16)
        self.assertFalse(u.active_pairs())

    def test_mutable_candidate_distinguishes_inputs(self):
        arms={}
        for s in ('gamma','delta'):
            cp=checkpoint(s,initial_override=self.witness['initial_state'])
            arm=resume(cp);arms[s]=arm
            self.assertTrue(arm['receiver_survives'] and arm['mutable'] and arm['released'])
        self.assertNotEqual(arms['gamma']['output'],arms['delta']['output'])

    def test_mutable_candidate_output_cut_not_necessary(self):
        for s in ('gamma','delta'):
            cp=checkpoint(s,initial_override=self.witness['initial_state'])
            self.assertTrue(resume(cp,cut=(cp['roles']['receiver'],2))['released'])

    def test_no_contact_control_remains_dormant(self):
        u=Universe.from_state(self.witness['initial_state'])
        self.assertFalse(u.active_pairs())
        self.assertIn((16,0),u.wires)

    def test_duplicate_candidates_not_independent(self):
        cases=self.report['double_swap_holdout']['mutable_common_release_examples']
        self.assertEqual(len(cases),2)
        self.assertEqual(digest(cases[0]['initial_state']),digest(cases[1]['initial_state']))
        self.assertEqual(self.report['distinct_mutable_common_release_unique_graphs'],1)

    def test_robustness_all_pairs(self):
        check=self.report['selected_mutable_witness_robustness']['counts']
        self.assertEqual(check['arms'],148)
        self.assertEqual(check['paired_distinct_mutable_release'],74)

    def test_small_bounded_search_is_deterministic(self):
        a=dual_swap_survey(33033,50)
        b=dual_swap_survey(33033,50)
        self.assertEqual(a,b)
        self.assertEqual(a['counts']['attempts'],50)

if __name__=='__main__':unittest.main()
