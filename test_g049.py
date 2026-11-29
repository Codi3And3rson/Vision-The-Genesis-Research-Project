"""Scientific acceptance and falsification tests for G-049."""
import copy
import itertools
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from genesis_kernel import Universe
from g016_port import token
from g049_endogenous import (ROOT,KERNEL_SHA,ROLES,EDGES,INITIAL_READOUT,BIT_SYMBOL,
    INVERSE, initial,execute,run,readout,output_bit,helper_panel,intervention,
    no_source,receiver_cut,source_bridge_cut,robustness,experiment)
from g049_verify_package import verify,replay

class InitialGeometry(unittest.TestCase):
    def test_initial_graph_same_edges(self):
        a,_=initial('G');b,_=initial('D');self.assertEqual(a.state()['wires'],b.state()['wires'])
    def test_initial_graph_only_symbol_differs(self):
        a,_=initial('G');b,_=initial('D');self.assertEqual(a.agents[1],b.agents[1]);
        self.assertEqual({n for n in a.agents if a.agents[n]!=b.agents[n]},{2})
    def test_single_initial_pair_gamma(self):
        u,_=initial('G');self.assertEqual(u.active_pairs(),[(1,2)])
    def test_single_initial_pair_delta(self):
        u,_=initial('D');self.assertEqual(u.active_pairs(),[(1,2)])
    def test_only_six_agents(self):
        u,_=initial('G');self.assertEqual(len(u.agents),6)
    def test_initial_readouts_identical(self):
        for b in 'GD':
            u,r=initial(b);self.assertEqual(readout(u,r),INITIAL_READOUT)
    def test_no_dangling_wires(self):
        for b in 'GD':initial(b)[0].validate()
    def test_invalid_input(self):
        for b in ('','X','GG',None):
            with self.subTest(bit=b),self.assertRaises(ValueError):initial(b)
    def test_invalid_helper_alphabet(self):
        for h in (('delta',),('gamma','epsilon'),('x','delta')):
            with self.subTest(h=h),self.assertRaises(ValueError):initial('G',helpers=h)
    def test_predeclared_principal_attachment_not_active(self):
        for b in 'GD':
            u,_=initial(b);self.assertEqual(u.wires[(3,0)],(2,2))

class DerivedMessage(unittest.TestCase):
    def test_gamma_maps_to_delta(self):self.assertEqual(run('G')['terminal_bit'],'D')
    def test_delta_maps_to_gamma(self):self.assertEqual(run('D')['terminal_bit'],'G')
    def test_gamma_has_three_rewrites(self):self.assertEqual(run('G')['native_rewrites'],3)
    def test_delta_has_seven_rewrites(self):self.assertEqual(run('D')['native_rewrites'],7)
    def test_gamma_second_carrier_native_born(self):
        self.assertTrue(run('G')['receiver_events'][0]['native_born'])
    def test_delta_second_carrier_native_born(self):
        self.assertTrue(run('D')['receiver_events'][0]['native_born'])
    def test_unique_receiver_event(self):
        for b in 'GD':self.assertEqual(len(run(b)['receiver_events']),1)
    def test_receiving_step_after_source(self):
        for b in 'GD':self.assertGreater(run(b)['receiver_events'][0]['event'],0)
    def test_gamma_requires_intermediate_native_reaction(self):
        r=run('G',trace=True);self.assertEqual([e['rule'] for e in r['events']],
            ['gamma-gamma','gamma-delta','gamma-delta'])
    def test_gamma_activation_chain_reaches_source(self):
        r=run('G',trace=True);self.assertIsNone(r['events'][0]['activation_parent']);
        self.assertEqual(r['events'][1]['activation_parent'],0)
        self.assertEqual(r['events'][2]['activation_parent'],1)
    def test_delta_activation_chain_reaches_source(self):
        r=run('D',trace=True);self.assertEqual(r['events'][1]['activation_parent'],0)
    def test_terminal_register_is_surviving_agent(self):
        for b in 'GD':
            r=run(b,trace=True);self.assertIn(4,dict(r['final_state']['agents']))
    def test_receiver_is_consumed(self):
        for b in 'GD':
            r=run(b,trace=True);self.assertNotIn(3,dict(r['final_state']['agents']))
    def test_correct_terminal_tokens(self):
        for b in 'GD':
            r=run(b);self.assertEqual(r['terminal_observation'],
               {'status':'linked','symbol':BIT_SYMBOL[INVERSE[b]],'peer_port':0})
    def test_both_terminal_worlds_quiescent(self):
        for b in 'GD':self.assertEqual(run(b)['terminal_active_pairs'],[])
    def test_native_births(self):
        for b in 'GD':self.assertGreater(run(b)['native_births'],0)
    def test_no_host_contacts_after_init(self):
        for b in 'GD':self.assertTrue(run(b)['no_host_contacts_or_packet_allocation_after_initialization'])
    def test_gd_initial_role_constant(self):
        self.assertEqual(run('G')['input_role_agent'],run('D')['input_role_agent'])
    def test_distinct_terminal_outputs(self):
        self.assertNotEqual(run('G')['terminal_observation'],run('D')['terminal_observation'])
    def test_native_event_hashes(self):
        for b in 'GD':
            r=run(b,trace=True);self.assertEqual(r['events'][-1]['after_sha256'],r['final_sha256'])

class Interventions(unittest.TestCase):
    def test_source_cut_gamma_no_activities(self):self.assertEqual(no_source('G')['native_rewrites'],0)
    def test_source_cut_delta_no_activities(self):self.assertEqual(no_source('D')['native_rewrites'],0)
    def test_receiver_cut_gamma_blocks_output(self):self.assertEqual(receiver_cut('G')['computed_second_message'],'?')
    def test_receiver_cut_delta_blocks_output(self):self.assertEqual(receiver_cut('D')['computed_second_message'],'?')
    def test_bridge_cut_gamma_blocks_delivery(self):self.assertEqual(source_bridge_cut('G')['receiver_carrier_symbols'],[])
    def test_bridge_cut_delta_retains_gamma_path(self):self.assertEqual(source_bridge_cut('D')['computed_second_message'],'G')
    def test_only_two_gamma_delta_helper_assignments(self):self.assertEqual(len(helper_panel()),4)
    def test_one_helper_pair_succeeds(self):self.assertEqual(sum(x['full_inversion'] for x in helper_panel()),1)
    def test_correct_helper_pair_only(self):
        self.assertEqual([(x['helper_delta_position'],x['helper_gamma_position']) for x in helper_panel() if x['full_inversion']],[('delta','gamma')])
    def test_no_fuel_allows_no_rewrite(self):
        for bit in 'GD':
            u,r=initial(bit,fuel=0)
            with self.assertRaises(RuntimeError):execute(u,r)
    def test_fuel_cap_interrupts_before_receiver(self):
        u,r=initial('G',fuel=2)
        with self.assertRaises(RuntimeError):execute(u,r)
        self.assertEqual(readout(u,r),INITIAL_READOUT)
    def test_capacity_prevents_commutation(self):
        u,r=initial('D',capacity=7)
        with self.assertRaises(RuntimeError):execute(u,r)
        self.assertEqual(u.tick,0)

class Robustness(unittest.TestCase):
    def test_max_schedule_gamma(self):self.assertEqual(run('G',scheduler='max')['terminal_bit'],'D')
    def test_max_schedule_delta(self):self.assertEqual(run('D',scheduler='max')['terminal_bit'],'G')
    def test_random_schedulers_gamma(self):
        for i in range(12):self.assertEqual(run('G',scheduler='random',seed=i)['terminal_bit'],'D')
    def test_random_schedulers_delta(self):
        for i in range(12):self.assertEqual(run('D',scheduler='random',seed=i)['terminal_bit'],'G')
    def test_agent_relabel_gamma(self):
        for i in range(12):self.assertEqual(run('G',relabel_seed=i)['terminal_bit'],'D')
    def test_agent_relabel_delta(self):
        for i in range(12):self.assertEqual(run('D',relabel_seed=i)['terminal_bit'],'G')
    def test_relabel_and_scheduling(self):self.assertEqual(robustness(16)['total_comparisons'],96)
    def test_invalid_scheduler_rejected(self):
        with self.assertRaises(ValueError):run('G',scheduler='bad')

class ArchivedAndReplay(unittest.TestCase):
    def test_archive_replay_gamma(self):self.assertEqual(replay(run('G',trace=True)),3)
    def test_archive_replay_delta(self):self.assertEqual(replay(run('D',trace=True)),7)
    def test_tamper_rule_rejected(self):
        w=run('G',trace=True);w['events'][1]['rule']='delta-delta'
        with self.assertRaises(AssertionError):replay(w)
    def test_tamper_birth_rejected(self):
        w=run('D',trace=True);w['events'][0]['born_ids']=[]
        with self.assertRaises(AssertionError):replay(w)
    def test_tamper_hash_rejected(self):
        w=run('G',trace=True);w['events'][0]['after_sha256']='0'*64
        with self.assertRaises(AssertionError):replay(w)
    def test_tamper_wire_rejected(self):
        w=run('D',trace=True);w['initial_state']['wires']=[]
        with self.assertRaises(AssertionError):replay(w)
    def test_tamper_ancestor_rejected(self):
        w=run('G',trace=True);w['events'][2]['activation_parent']=0
        with self.assertRaises(AssertionError):replay(w)
    def test_archive_manifest_verifies(self):self.assertTrue(verify()['computed_binary_inversion_confirmed'])
    def test_full_recompute_verifies(self):self.assertTrue(verify(full=True)['full_recomputation'])
    def test_serialized_result_matches_source(self):
        a=json.loads((ROOT/'g049_results.json').read_text());self.assertEqual(a['kernel_sha256'],KERNEL_SHA)
    def test_first_input_symbol_is_not_second_preencoded_symbol(self):
        a=run('G');b=run('D')
        self.assertEqual(a['computed_second_message'],'D');self.assertEqual(b['computed_second_message'],'G')
    def test_no_claim_of_independent_new_entropy(self):
        self.assertFalse(experiment()['independent_new_entropy_demonstrated'])

if __name__=='__main__':unittest.main()
