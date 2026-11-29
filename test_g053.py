"""G-053 native-observation normalization and deliberate negative controls."""
import json,unittest
from pathlib import Path
from g050_nand import BITS,EXPECTED
from g053_normalizer import (CONTEXTS,VARIANTS,EXPECTED_TOKEN,START_TOKEN,
                             initialize,run,experiment)
from g053_receiver_screen import screen
ROOT=Path(__file__).resolve().parent

class G053Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved=json.loads((ROOT/'g053_results.json').read_text())
        cls.screened=json.loads((ROOT/'g053_receiver_screen.json').read_text())

    def test_two_receiver_topologies(self):self.assertEqual(set(VARIANTS),{'A','B'})
    def test_four_independent_binary_assignments(self):self.assertEqual(set(BITS),{'GG','GD','DG','DD'})
    def test_nine_preconstructed_agents(self):
        for v in VARIANTS:
            for w in BITS:self.assertEqual(len(initialize(w,v)[0].agents),9)
    def test_ten_or_eleven_initial_edges(self):
        for v,n in [('A',10),('B',11)]:
            u,_=initialize('GG',v)
            self.assertEqual(len(u.wires)//2,n)
    def test_no_premature_downstream_activity(self):
        for v in VARIANTS:
            for w in BITS:self.assertEqual(initialize(w,v)[0].active_pairs(),[(1,2)])
    def test_same_wire_geometry_all_four_inputs(self):
        for v in VARIANTS:
            s=[initialize(w,v)[0].state()['wires'] for w in BITS]
            self.assertTrue(all(k==s[0] for k in s))
    def test_initial_observation_is_preexisting_gamma_marker(self):
        for v in VARIANTS:
            for w in BITS:self.assertEqual(run(w,variant=v)['initial_observation'],START_TOKEN)
    def test_baseline_exact_NAND_observation(self):
        for v in VARIANTS:
            for w in BITS:self.assertEqual(run(w,variant=v)['terminal_observation'],EXPECTED_TOKEN[w])
    def test_baseline_correct_NAND_bit(self):
        for v in VARIANTS:
            for w in BITS:self.assertEqual(run(w,variant=v)['terminal_bit'],EXPECTED[w])
    def test_each_carrier_is_native_born(self):
        for v in VARIANTS:
            for w in BITS:self.assertTrue(run(w,variant=v)['receiver_events'][0]['native_born'])
    def test_two_sender_auxiliary_ports_occupied(self):
        for v in VARIANTS:
            for w in BITS:
                self.assertEqual(sum(p is not None for p in run(w,variant=v)['receiver_events'][0]['aux_peers']),2)
    def test_native_baselines_have_zero_host_operations(self):
        for v in VARIANTS:
            for w in BITS:
                s=run(w,variant=v)
                self.assertEqual(s['runtime_host_connections'],0)
                self.assertEqual(s['runtime_host_agent_allocations'],0)
                self.assertEqual(s['runtime_host_disconnections'],0)
    def test_cut_is_host_only_control(self):
        for v in VARIANTS:
            for w in BITS:
                s=run(w,variant=v,sever=True)
                self.assertEqual(s['runtime_host_disconnections'],2)
                self.assertTrue(s['counterfactual_host_severance'])
    def test_counterfactual_has_identical_initial_world(self):
        for v in VARIANTS:
            for w in BITS:
                self.assertEqual(run(w,variant=v,trace=True)['initial_state'],
                                 run(w,variant=v,sever=True,trace=True)['initial_state'])
    def test_exact_output_invariance_under_host_severance(self):
        for v in VARIANTS:
            for w in BITS:
                self.assertEqual(run(w,variant=v)['terminal_observation'],
                                 run(w,variant=v,sever=True)['terminal_observation'])
    def test_all_output_registers_survive(self):
        for v in VARIANTS:
            for w in BITS:self.assertTrue(run(w,variant=v)['register_survives'])
    def test_all_witnesses_quiescent(self):
        for v in VARIANTS:
            for w in BITS:
                self.assertFalse(run(w,variant=v)['terminal_active_pairs'])
                self.assertFalse(run(w,variant=v,sever=True)['terminal_active_pairs'])
    def test_delta_output_native_born(self):
        for v in VARIANTS:self.assertTrue(run('GG',variant=v)['terminal_peer_native_born'])
    def test_gamma_output_is_original_marker(self):
        for v in VARIANTS:
            for w in ('GD','DG','DD'):self.assertFalse(run(w,variant=v)['terminal_peer_native_born'])
    def test_gamma_peer_is_aux_port(self):
        for v in VARIANTS:
            for w in ('GD','DG','DD'):self.assertEqual(run(w,variant=v)['terminal_peer'][1],2)
    def test_delta_peer_is_principal_port(self):
        for v in VARIANTS:self.assertEqual(run('GG',variant=v)['terminal_peer'][1],0)
    def test_no_trigger_remains_default(self):
        for v in VARIANTS:
            for w in BITS:
                a=run(w,variant=v,source_cut=0)
                self.assertEqual(a['native_rewrites'],0)
                self.assertEqual(a['terminal_observation'],START_TOKEN)
    def test_schedulers_min_max_random(self):
        for v in VARIANTS:
            for w in BITS:
                for sch in ('min','max','random'):
                    self.assertEqual(run(w,variant=v,scheduler=sch,seed=12)['terminal_observation'],EXPECTED_TOKEN[w])
    def test_relabeling_stability(self):
        for v in VARIANTS:
            for w in BITS:
                for relabel_seed in (0,3,7):
                    self.assertEqual(run(w,variant=v,scheduler='random',seed=47,
                                         relabel_seed=relabel_seed)['terminal_observation'],EXPECTED_TOKEN[w])
    def test_perturbations_include_three_sender_ports(self):
        self.assertEqual(len(CONTEXTS),10)
    def test_contexts_clean_equal(self):
        for v in VARIANTS:
            for w in BITS:
                d=self.saved['initial_context_experiments'][v]['clean'][w]
                self.assertTrue(d['same_exact_observation'])
                self.assertTrue(d['native_matches_canonical'])
    def test_context_7_1_all_three_symbols_stable(self):
        for v in VARIANTS:
            for sym in ('epsilon','gamma','delta'):
                for w in BITS:
                    d=self.saved['initial_context_experiments'][v][f'{sym}@7.1'][w]
                    self.assertTrue(d['same_exact_observation'])
    def test_context_8_2_all_three_symbols_stable(self):
        for v in VARIANTS:
            for sym in ('epsilon','gamma','delta'):
                for w in BITS:
                    d=self.saved['initial_context_experiments'][v][f'{sym}@8.2'][w]
                    self.assertTrue(d['same_exact_observation'])
    def test_context_8_1_epsilon_breaks_GD(self):
        for v in VARIANTS:
            self.assertFalse(self.saved['initial_context_experiments'][v]['epsilon@8.1']['GD']['same_exact_observation'])
    def test_context_8_1_gamma_breaks_GD(self):
        for v in VARIANTS:
            self.assertFalse(self.saved['initial_context_experiments'][v]['gamma@8.1']['GD']['same_exact_observation'])
    def test_context_8_1_delta_does_not_break_GD(self):
        for v in VARIANTS:
            self.assertTrue(self.saved['initial_context_experiments'][v]['delta@8.1']['GD']['same_exact_observation'])
    def test_context_pairs_eighty(self):self.assertEqual(self.saved['context_world_pairs'],80)
    def test_only_four_context_disagreements(self):self.assertEqual(len(self.saved['context_exact_observation_mismatches']),4)
    def test_relabel_robustness_384(self):
        self.assertEqual(self.saved['robustness']['trials'],384)
        self.assertEqual(self.saved['robustness']['observation_failures'],0)
    def test_archived_rewrites_147(self):self.assertEqual(self.saved['archived_native_rewrites'],147)
    def test_screen_2112_designs(self):self.assertEqual(self.screened['candidate_designs'],2112)
    def test_screen_1916_valid_four_world_pairs(self):self.assertEqual(self.screened['valid_four_world_pairs'],1916)
    def test_screen_418_exact_aux_invariant(self):self.assertEqual(self.screened['exact_aux_invariant'],418)
    def test_screen_364_surviving_NAND(self):self.assertEqual(self.screened['surviving_linked_NAND_witnesses'],364)
    def test_screen_no_uniform_principal_outputs(self):self.assertEqual(self.screened['both_terminal_peer_principals'],0)
    def test_screen_no_native_born_terminal_both_values(self):self.assertEqual(self.screened['both_terminal_peers_native_born'],0)
    def test_screen_no_both_values_free_aux(self):self.assertEqual(self.screened['both_terminal_peer_auxiliaries_free'],0)
    def test_no_physical_normalization_claim(self):self.assertFalse(self.saved['native_physical_carrier_detachment_demonstrated'])
    def test_no_modular_isolation_claim(self):self.assertFalse(self.saved['isolated_NAND_module_composition_demonstrated'])
    def test_no_native_XOR_claim(self):self.assertFalse(self.saved['native_XOR_demonstrated'])
    def test_full_recomputation_matches_archive(self):self.assertEqual(experiment(),self.saved)
    def test_full_bounded_screen_recomputation(self):self.assertEqual(screen(),self.screened)

if __name__=='__main__':unittest.main()
