"""G-032 checks: time-localized host cuts, no decoded-output causality claim."""
import hashlib
import json
import unittest
from pathlib import Path

from genesis_kernel import Universe
from g016_port import token
from g032_junction import (DESIGNS,execute,critical_junction,instantiate,
                          local_rewiring_survey,replay,robustness,swap_graph)

HERE=Path(__file__).resolve().parent


class PostDecodeJunctionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=json.loads((HERE/'g032_results.json').read_text())
        cls.w=cls.report['witnesses']['two_port']

    def test_01_original_kernel_hash(self):
        self.assertEqual(hashlib.sha256((HERE/'genesis_kernel.py').read_bytes()).hexdigest(),
                         self.report['founding_kernel_sha256'])
        self.assertEqual(self.report['founding_kernel_sha256'],
            '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')

    def test_02_same_initial_world_for_binary_arms(self):
        self.assertEqual(self.w['gamma']['none']['initial_hash'],
                         self.w['delta']['none']['initial_hash'])

    def test_03_binary_outputs_differ(self):
        self.assertNotEqual(self.w['gamma']['none']['after'],self.w['delta']['none']['after'])

    def test_04_reference_receiver_survives(self):
        self.assertTrue(all(self.w[s]['none']['receiver_survives'] for s in ('gamma','delta')))

    def test_05_reference_release_both_branches(self):
        self.assertTrue(all(self.w[s]['none']['released'] for s in ('gamma','delta')))

    def test_06_first_change_precedes_release(self):
        for s in ('gamma','delta'):
            x=self.w[s]['none']
            self.assertTrue(x['first_change_step']<x['release_step'])

    def test_07_intervention_window_really_exists(self):
        self.assertTrue(all(self.w[s]['junction']['window_exists'] for s in ('gamma','delta')))

    def test_08_late_junction_cut_blocks_both(self):
        for s in ('gamma','delta'):
            x=self.w[s]['junction']
            self.assertTrue(x['intervention_effective'])
            self.assertFalse(x['released'])

    def test_09_output_cut_does_not_block_release(self):
        for s in ('gamma','delta'):
            x=self.w[s]['receiver']
            self.assertTrue(x['intervention_effective'])
            self.assertTrue(x['released'])

    def test_10_other_latch_cut_is_necessary(self):
        for s in ('gamma','delta'):
            self.assertFalse(self.w[s]['cap_a']['released'])

    def test_11_only_native_rewrites_counted_as_native(self):
        for s in ('gamma','delta'):
            for key,x in self.w[s].items():
                self.assertEqual(sum(e['kind']=='native_rewrite' for e in x['events']),
                                 x['native_rewrites'])
                self.assertEqual(sum(e['kind']=='host_ablation' for e in x['events']),
                                 int(key!='none'))

    def test_12_all_histories_replay(self):
        arms=[a for d in self.report['witnesses'].values() for br in d.values() for a in br.values()]
        checks=[replay(x) for x in arms]
        self.assertEqual(sum(k for k,c in checks),self.report['archived_native_rewrites'])
        self.assertEqual(sum(c for k,c in checks),self.report['archived_host_ablations'])

    def test_13_relabel_sample(self):
        for n in (0,1,2,9):
            for s in ('gamma','delta'):
                control=execute('two_port',s,relabel_seed=n)
                junction=execute('two_port',s,'junction',relabel_seed=n)
                output=execute('two_port',s,'receiver',relabel_seed=n)
                self.assertTrue(control['window_exists'])
                self.assertFalse(junction['released'])
                self.assertTrue(output['released'])

    def test_14_schedule_sample(self):
        for scheduler,seed in (('min',0),('max',0),('random',0),('random',7)):
            for s in ('gamma','delta'):
                x=execute('two_port',s,scheduler=scheduler,schedule_seed=seed)
                self.assertTrue(x['window_exists'])
                self.assertFalse(execute('two_port',s,'junction',scheduler=scheduler,schedule_seed=seed)['released'])

    def test_15_relabel_counts_complete(self):
        counts=self.report['robustness']['counts']
        self.assertEqual(counts['relabel_causal_pass'],counts['relabel_arms'])
        self.assertEqual(counts['schedule_causal_pass'],counts['schedule_arms'])

    def test_16_two_search_cohorts_distinct(self):
        a=self.report['local_rewiring_search'];b=self.report['local_rewiring_holdout']
        self.assertNotEqual(a['seed'],b['seed'])
        self.assertEqual(a['attempts'],2400)
        self.assertEqual(b['attempts'],2400)

    def test_17_no_output_necessity_discovered(self):
        for key in ('local_rewiring_search','local_rewiring_holdout'):
            x=self.report[key]
            self.assertEqual(x['counts'].get('output_cut_blocks_release_both',0),0)
            self.assertEqual(x['positive_output_necessity'],[])

    def test_18_postdecoding_junction_necessary_in_scored_candidates(self):
        for key in ('local_rewiring_search','local_rewiring_holdout'):
            c=self.report[key]['counts']
            self.assertGreater(c['postdecoded_windows_with_output_distinction'],0)
            self.assertEqual(c['postdecoded_windows_with_output_distinction'],
                             c['junction_necessary_both'])

    def test_19_local_rewire_short_reproducibility(self):
        a=local_rewiring_survey(seed=32032,attempts=32)
        b=local_rewiring_survey(seed=32032,attempts=32)
        self.assertEqual(a,b)

    def test_20_wrong_intervention_rejected(self):
        with self.assertRaises(ValueError):execute('two_port','gamma',intervention='repair')

    def test_21_no_host_regeneration(self):
        for s in ('gamma','delta'):
            original=self.w[s]['none'];cut=self.w[s]['junction']
            self.assertEqual(original['initial_hash'],cut['initial_hash'])
            self.assertEqual(original['prepared_hash'],cut['prepared_hash'])
            self.assertEqual(original['attached_hash'],cut['attached_hash'])

    def test_22_original_gate_is_protected(self):
        u,loc,roles,_=instantiate('two_port')
        self.assertIn((roles['next_gate'],0),u.wires)
        self.assertEqual(u.active_pairs(),[])

    def test_23_no_full_objective_claim(self):
        self.assertFalse(self.report['primary_objective_met'])
        self.assertTrue(self.report['narrow_post_decoding_junction_demonstrated'])

if __name__=='__main__':unittest.main()
