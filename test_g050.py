"""G-050 focused regressions: native two-input NAND, provenance and causal controls."""
from __future__ import annotations
import copy
import unittest
from genesis_kernel import Universe,digest
from g050_nand import (BITS,EDGES,EXPECTED,NATIVE_REWRITES,INITIAL_OBSERVATION,
                       initialize,observe,output_symbol,run,experiments)
from g050_verify_package import replay

class TestG050Nand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=experiments()

    def test_four_rows(self):self.assertEqual(self.result['register_terminal_truth_table'],EXPECTED)
    def test_carrier_rows(self):self.assertEqual(self.result['native_carrier_truth_table'],EXPECTED)
    def test_truth_table_function(self):self.assertEqual(list(EXPECTED.values()),list('DGGG'))
    def test_both_bits_necessary(self):
        m=self.result['register_terminal_truth_table']
        self.assertNotEqual(m['GG'],m['GD'])
        self.assertNotEqual(m['GG'],m['DG'])
    def test_one_active_initial_pair(self):
        for bits in BITS:
            u,roles=initialize(bits)
            with self.subTest(bits=bits):self.assertEqual(u.active_pairs(),[(1,2)])
    def test_exact_agents(self):
        for bits in BITS:
            u,roles=initialize(bits)
            with self.subTest(bits=bits):self.assertEqual(len(u.agents),8)
    def test_exact_wires(self):
        for bits in BITS:
            u,_=initialize(bits)
            with self.subTest(bits=bits):self.assertEqual(len(u.wires)//2,9)
    def test_same_initial_wires(self):
        initial=[initialize(x)[0].state()['wires'] for x in BITS]
        self.assertEqual(initial,[initial[0]]*4)
    def test_only_source_symbol_changes(self):
        states=[initialize(x)[0].state() for x in BITS]
        for i in range(8):
            if i not in (1,5):self.assertEqual({str(s['agents'][i]) for s in states},{str(states[0]['agents'][i])})
    def test_receiver_is_delta(self):
        for b in BITS:self.assertEqual(initialize(b)[0].agents[3],'delta')
    def test_register_is_delta(self):
        for b in BITS:self.assertEqual(initialize(b)[0].agents[4],'delta')
    def test_register_initial_token(self):
        for bits in BITS:
            u,r=initialize(bits)
            self.assertEqual(observe(u,r),INITIAL_OBSERVATION)
    def test_finite_resource_budgets(self):
        for bits in BITS:
            u,r=initialize(bits)
            self.assertEqual((u.capacity,u.fuel),(180,150))
    def test_no_runtime_host_contacts(self):
        for bits in BITS:
            w=self.result['four_case_witnesses'][bits]
            self.assertEqual(w['runtime_host_connects'],0)
            self.assertEqual(w['runtime_host_agent_allocations'],0)
    def test_natively_born_carrier(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            self.assertEqual(len(r['receiver_events']),1)
            self.assertTrue(r['receiver_events'][0]['native_born'])
    def test_carrier_truth(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            self.assertEqual(r['receiver_events'][0]['carrier_bit'],EXPECTED[bits])
    def test_receiver_original(self):
        for bits in BITS:self.assertEqual(self.result['four_case_witnesses'][bits]['receiver_events'][0]['receiver_symbol'],'delta')
    def test_register_link_to_native_principal(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            self.assertTrue(r['final_peer_native_born'])
            self.assertEqual(r['final_peer'][1],0)
    def test_register_terminal(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            self.assertEqual(r['terminal_observation']['peer_port'],0)
            self.assertEqual(r['terminal_bit'],EXPECTED[bits])
    def test_agent_4_survives(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            self.assertIn([4,'delta'],r['final_state']['agents'])
    def test_quiescence(self):
        for bits in BITS:self.assertEqual(self.result['four_case_witnesses'][bits]['terminal_active_pairs'],[])
    def test_native_step_counts(self):
        for bits in BITS:
            self.assertEqual(self.result['four_case_witnesses'][bits]['native_rewrites'],NATIVE_REWRITES[bits])
    def test_total_archived_steps(self):self.assertEqual(self.result['total_archived_native_rewrites'],37)
    def test_all_native_steps_replay(self):
        for bits in BITS:
            self.assertEqual(replay(self.result['four_case_witnesses'][bits],bits),NATIVE_REWRITES[bits])
    def test_all_sources_descend_from_first_pair(self):
        for bits in BITS:
            w=self.result['four_case_witnesses'][bits]
            for i,e in enumerate(w['events']):
                if i==0:self.assertIsNone(e['activation_parent'])
                else:
                    p=e['activation_parent']
                    self.assertTrue(isinstance(p,int) and 0<=p<i)
                    while p:
                        p=w['events'][p]['activation_parent']
                        self.assertTrue(isinstance(p,int) and 0<=p<i)
    def test_birth_before_reception(self):
        for bits in BITS:
            r=self.result['four_case_witnesses'][bits]
            hit=r['receiver_events'][0]
            self.assertLess(hit['birth_event'],hit['event'])
    def test_initial_state_roundtrip(self):
        for bits in BITS:
            u,r=initialize(bits)
            self.assertEqual(Universe.from_state(u.state()).state(),u.state())
    def test_final_hash(self):
        for bits in BITS:
            w=self.result['four_case_witnesses'][bits]
            self.assertEqual(digest(w['final_state']),w['final_sha256'])
    def test_source_cut_no_computation(self):
        for bits in BITS:
            w=self.result['controls']['source_disabled'][bits]
            self.assertEqual(w['native_rewrites'],0)
            self.assertEqual(w['terminal_observation'],INITIAL_OBSERVATION)
    def test_receiver_cut_no_record(self):
        for bits in BITS:
            w=self.result['controls']['receiver_disconnected'][bits]
            self.assertEqual(w['receiver_events'],[])
            self.assertEqual(w['terminal_observation'],INITIAL_OBSERVATION)
    def test_register_cut_no_record(self):
        for bits in BITS:
            w=self.result['controls']['register_disconnected'][bits]
            self.assertEqual(w['terminal_observation'],{'status':'free'})
    def test_b_route_cut_perturbs_truth(self):
        r=self.result['controls']['input_b_route_disconnected']
        self.assertEqual(r['GG']['native_rewrites'],1)
        self.assertNotEqual(r['GG']['terminal_observation'],self.result['four_case_witnesses']['GG']['terminal_observation'])
    def test_secondary_relay_cut_perturbs_truth(self):
        r=self.result['controls']['secondary_delta_relay_disconnected']
        self.assertEqual(r['GD']['receiver_events'],[])
        self.assertEqual(r['GD']['terminal_observation'],INITIAL_OBSERVATION)
    def test_initial_wire_removal_index_validation(self):
        with self.assertRaises(ValueError):initialize('GG',cuts=(99,))
    def test_symbol_input_validation(self):
        for bits in ('','G','XX','DDD','AX'):
            with self.assertRaises(ValueError):initialize(bits)
    def test_low_fuel_interrupts(self):
        for bits in BITS:
            with self.assertRaises(RuntimeError):run(bits,fuel=1,strict=False)
    def test_source_without_fuel_no_transition(self):
        u,r=initialize('GG',fuel=0)
        with self.assertRaises(RuntimeError):u.rewrite(1,2)
    def test_capacity_gate(self):
        u,r=initialize('DG',capacity=8)
        with self.assertRaises(RuntimeError):u.rewrite(1,2)
    def test_no_extra_rule(self):self.assertFalse(self.result['open_ended_native_assembly_demonstrated'])
    def test_not_claiming_entropy(self):self.assertFalse(self.result['independent_new_entropy_demonstrated'])
    def test_not_claiming_intelligence(self):self.assertFalse(self.result['autonomous_intelligence_demonstrated'])
    def test_no_xor_claim(self):self.assertFalse(self.result['xor_demonstrated'])
    def test_relabel_baseline(self):
        for bits in BITS:
            for seed in range(1,9):
                with self.subTest(bits=bits,seed=seed):
                    self.assertEqual(run(bits,relabel_seed=seed,strict=False)['terminal_bit'],EXPECTED[bits])
    def test_max_schedule(self):
        for bits in BITS:self.assertEqual(run(bits,scheduler='max',strict=False)['terminal_bit'],EXPECTED[bits])
    def test_random_schedule(self):
        for bits in BITS:
            for seed in range(12):
                self.assertEqual(run(bits,scheduler='random',seed=seed,strict=False)['terminal_bit'],EXPECTED[bits])
    def test_many_relabel_comparisons_recorded(self):
        self.assertEqual(self.result['robustness']['scheduler_relabel_comparisons'],384)
        self.assertEqual(self.result['robustness']['failed'],0)
    def test_many_random_trials_recorded(self):self.assertEqual(self.result['robustness']['random_unrelabelled_trials'],160)
    def test_tampered_rewrite_rule_rejected(self):
        for bits in BITS:
            w=copy.deepcopy(self.result['four_case_witnesses'][bits]);w['events'][0]['rule']='fictional'
            with self.assertRaises(AssertionError):replay(w,bits)
    def test_tampered_state_hash_rejected(self):
        for bits in BITS:
            w=copy.deepcopy(self.result['four_case_witnesses'][bits]);w['events'][0]['after_sha256']='0'*64
            with self.assertRaises(AssertionError):replay(w,bits)
    def test_tampered_born_carrier_rejected(self):
        for bits in BITS:
            w=copy.deepcopy(self.result['four_case_witnesses'][bits]);w['receiver_events'][0]['native_born']=False
            with self.assertRaises(AssertionError):replay(w,bits)
    def test_tampered_output_rejected(self):
        for bits in BITS:
            w=copy.deepcopy(self.result['four_case_witnesses'][bits]);w['terminal_bit']='?' 
            with self.assertRaises(AssertionError):replay(w,bits)
    def test_complete_recompute(self):self.assertEqual(experiments(),self.result)

if __name__=='__main__':unittest.main()
