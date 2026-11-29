"""G-052 isolation tests, including live source/intervention and bounded screens."""
import unittest,json
from pathlib import Path
from g052_isolation import (WORDS,EXPECTED_CASCADE,BRIDGE,SOURCE,RECEIVER,
                            boundary_certificate,execute,experiment)
from g052_sender_screen import experiment as sender_screen
from g052_decoder_search import experiment as decoder_screen
ROOT=Path(__file__).resolve().parent
class G052Tests(unittest.TestCase):
    def test_partition_two_six_agent_sets(self):
        self.assertEqual(len(SOURCE),6);self.assertEqual(len(RECEIVER),6)
        self.assertFalse(set(SOURCE)&set(RECEIVER))
    def test_only_one_initial_bridge(self):
        x=boundary_certificate();self.assertEqual(len(x['original_crossing_edges']),1)
        self.assertEqual(x['initial_total_wires'],13)
        self.assertEqual(x['source_internal_wires'],7)
        self.assertEqual(x['recipient_internal_wires'],5)
    def test_boundary_correct(self):
        c=boundary_certificate();self.assertEqual(c['original_crossing_edges'],[[list(x) for x in BRIDGE]])
    def test_initial_only_sender_active(self):
        for w in WORDS:
            self.assertEqual(execute(w,trace=False)['initial_active_pairs'],[[1,2]])
    def test_original_truth(self):
        for w in WORDS:self.assertEqual(execute(w,trace=False)['terminal_bit'],EXPECTED_CASCADE[w])
    def test_no_runtime_host_mutations_in_baseline(self):
        for w in WORDS:
            r=execute(w,trace=False)
            self.assertEqual(r['runtime_host_agent_creation'],0)
            self.assertEqual(r['runtime_host_connections'],0)
            self.assertEqual(r['runtime_host_disconnections'],0)
    def test_first_receipt_native_born(self):
        for w in WORDS:self.assertTrue(execute(w,trace=False)['receiver_event']['native_born'])
    def test_first_carrier_both_aux_occupied(self):
        for w in WORDS:self.assertEqual(execute(w,trace=False)['receiver_event']['auxiliary_occupied_count'],2)
    def test_cut_is_declared_runtime_host_intervention(self):
        for w in WORDS:
            r=execute(w,intervene=True,trace=False)
            self.assertEqual(r['runtime_host_disconnections'],2)
            self.assertEqual(r['runtime_host_connections'],0)
    def test_intervention_same_initial_world(self):
        for w in WORDS:self.assertEqual(execute(w)['initial_state'],execute(w,intervene=True)['initial_state'])
    def test_intervention_changes_gamma_gamma_branches(self):
        for w in ('GGG','GGD'):
            self.assertEqual(execute(w)['terminal_bit'],'G')
            self.assertEqual(execute(w,intervene=True)['terminal_bit'],'D')
    def test_intervention_six_other_terminal_bits_same(self):
        for w in ('GDG','GDD','DGG','DGD','DDG','DDD'):
            self.assertEqual(execute(w)['terminal_bit'],execute(w,intervene=True)['terminal_bit'])
    def test_original_seed_constant_observation(self):
        for w in WORDS:self.assertEqual(execute(w)['initial_observation'],{'status':'linked','symbol':'delta','peer_port':1})
    def test_archive_eight_worlds_each(self):
        d=json.loads((ROOT/'g052_results.json').read_text())
        self.assertEqual(set(d['baseline_witnesses']),set(WORDS))
        self.assertEqual(set(d['auxiliary_severance_counterfactuals']),set(WORDS))
    def test_native_event_counts(self):
        d=json.loads((ROOT/'g052_results.json').read_text())
        self.assertEqual(d['baseline_rewrites_replayed'],104)
        self.assertEqual(d['control_rewrites_replayed'],81)
    def test_screen_full_truth_variants(self):
        d=sender_screen();self.assertEqual(d['full_truth_count'],2)
        self.assertEqual(d['fully_free_aux_carrier_count'],0)
    def test_screen_exact_family_size(self):
        d=sender_screen();self.assertEqual(d['screen_count'],128)
    def test_decoder_screen_has_no_NAND(self):
        d=decoder_screen();self.assertEqual(d['examined'],8064)
        self.assertEqual(d['nand_hit_count'],0)
    def test_decoder_screen_has_two_truths(self):
        d=decoder_screen();self.assertEqual(set(d['truth_histogram']),{'DDGD','DGDD'})
    def test_scheduler_min_max_random(self):
        for w in WORDS:
            for sch in ('min','max','random'):
                self.assertEqual(execute(w,scheduler=sch,seed=7,trace=False)['terminal_bit'],EXPECTED_CASCADE[w])
    def test_no_XOR_claim(self):
        d=json.loads((ROOT/'g052_results.json').read_text())
        self.assertFalse(d['native_XOR_verified'])
        self.assertFalse(d['fully_symbol_only_NAND_composition_verified'])
    def test_all_initial_topologies_match(self):
        states=[execute(w)['initial_state']['wires'] for w in WORDS]
        self.assertTrue(all(x==states[0] for x in states))
    def test_all_counterfactuals_quiescent(self):
        for w in WORDS:self.assertFalse(execute(w,intervene=True,trace=False)['terminal_active_pairs'])
    def test_terminal_states_really_differ(self):
        for w in WORDS:
            self.assertNotEqual(execute(w)['terminal_sha256'],execute(w,intervene=True)['terminal_sha256'])
if __name__=='__main__':unittest.main()
