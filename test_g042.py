"""G-042 native-open-loop routing and fixed-contact falsification tests."""
import hashlib,itertools,copy,json,unittest
from unittest.mock import patch
from genesis_kernel import Universe
from g041_gate_bank import run as graph_routed,seed
from g042_address import ShadowAddressPlan,run,binary_survey,schedule_survey,relabeling_control,KERNEL_SHA,ROOT
from g042_boundary import (root_seed,aux_packet,repeat_aux_pulses,
                           fixed_principal_control,survey)
from g042_verify_package import replay_open_loop,replay_fixed_aux,replay_principal

class ShadowPlannerTests(unittest.TestCase):
    def test_founding_rules_hash(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
    def test_five_agent_seed(self):
        u,r=seed();self.assertEqual(len(u.agents),5)
    def test_plan_reads_no_universe(self):
        self.assertEqual(ShadowAddressPlan.__dataclass_fields__['cursor'].default,6)
    def test_first_gamma_queued_native_delta(self):
        x=ShadowAddressPlan().next('gamma');self.assertEqual(x['queue_after'],[9,10]);self.assertEqual(x['native_allocations'],[9,10,11,12])
    def test_first_delta_queued_native_delta(self):
        x=ShadowAddressPlan().next('delta');self.assertEqual(x['queue_after'],[14]);self.assertEqual(len(x['native_allocations']),8)
    def test_gamma_followup(self):
        p=ShadowAddressPlan();p.next('gamma');x=p.next('gamma');self.assertEqual(x['gate_id'],9);self.assertEqual(x['queue_after'],[10,20,21])
    def test_delta_followup_spends(self):
        p=ShadowAddressPlan();p.next('gamma');x=p.next('delta');self.assertEqual(x['queue_after'],[10]);self.assertEqual(x['native_allocations'],[])
    def test_fifo_stall(self):
        p=ShadowAddressPlan();p.next('delta');p.next('delta');self.assertIsNone(p.next('gamma'))
    def test_invalid_symbols(self):
        with self.assertRaises(ValueError):ShadowAddressPlan().next('epsilon')
    def test_empty_words(self):
        with self.assertRaises(ValueError):run('')
    def test_open_loop_without_bank_reader(self):
        with patch('g042_address.bank',side_effect=AssertionError('Graph scan forbidden')):
            self.assertTrue(run('GGDGGDDG')['complete'])
    def test_observed_pool_matches_shadow(self):
        self.assertTrue(all(x['audit_bank_matches'] for x in run('GGDGGDDG',check_after=True)['stages']))
    def test_actual_native_born_gates(self):
        self.assertTrue(run('G'*50)['all_contacted_post_first_native_born'])
    def test_true_native_rewrites(self):
        self.assertTrue(all(x['native_rewrites']>0 for x in run('G'*12)['stages']))
    def test_no_additional_prebuilt_future_gates(self):
        self.assertEqual(run('G'*12)['stages'][0]['gate_id'],1)
    def test_host_still_contacts_every_packet(self):
        self.assertTrue(run('GG')['host_packet_creation_and_target_contact'])
    def test_gamma_100(self):
        r=run('G'*100,check_after=True);self.assertTrue(r['complete']);self.assertEqual(r['accepted'],100);self.assertEqual(len(r['predicted_queue_after']),101)
    def test_dd_stalls_on_third(self):
        r=run('DDG');self.assertFalse(r['complete']);self.assertEqual(r['accepted'],2)
    def test_gddd_stalls_on_fourth(self):
        r=run('GDDD');self.assertFalse(r['complete']);self.assertEqual(r['stalled_before'],4)
    def test_two_input_words_all_complete(self):
        for w in ('GG','GD','DG','DD'):self.assertTrue(run(w)['complete'])
    def test_mixed_eight_bit_witness(self):
        self.assertTrue(run('GGDGGDDG',check_after=True)['complete'])
    def test_all_eight_bit_counts(self):
        self.assertEqual(binary_survey(8)['depths']['8']['completed'],110)
    def test_root_cannot_decode_all_eight_bits(self):
        self.assertEqual(binary_survey(4)['depths']['4']['distinct_fixed_root_readouts'],2)
    def test_numeric_address_not_relabeling_invariant(self):
        self.assertFalse(relabeling_control()['shadow_address_matches_relabelled_target'])
    def test_matches_inherited_native_graph(self):
        for word in ('G','D','GG','GD','DG','DD','GGGGDGG','DGGDD'):
            a=run(word);b=graph_routed(({'G':'gamma','D':'delta'}[x] for x in word));self.assertEqual(a['final_hash'],b['final_hash'])
    def test_max_native_scheduler(self):
        for word in ('GGGGGG','DGDDD','GGDGG'):
            r=run(word,scheduler='max',check_after=True);self.assertEqual(r['accepted'],graph_routed(({'G':'gamma','D':'delta'}[x] for x in word))['accepted_prefix_length'])
    def test_random_native_scheduler(self):
        for s in range(8):self.assertTrue(run('DGGGGG',scheduler='random',scheduler_seed=s,check_after=True)['complete'])
    def test_scheduler_screen(self):
        self.assertEqual(schedule_survey(3)['counts']['checks'],56)
    def test_native_trace_replay(self):
        self.assertEqual(replay_open_loop(run('GGDGGDDG',trace=True)),19)
    def test_falsified_trace_rejected(self):
        t=run('GGDGGDDG',trace=True);t['stages'][0]['gate_id']=999
        with self.assertRaises(AssertionError):replay_open_loop(t)

class PhysicalDockTests(unittest.TestCase):
    def test_aux_seed_quiescent_and_dock_free(self):
        u,r=root_seed();self.assertFalse(u.active_pairs());self.assertNotIn((r,1),u.wires)
    def test_direct_aux_contact_not_active(self):
        r=aux_packet('gamma',('gamma','gamma'),())
        self.assertEqual(r['native_rewrites'],0);self.assertFalse(r['dock_released'])
    def test_active_pair_packet_without_dock_still_computes(self):
        u,r=root_seed();a=u.new_agent('gamma');b=u.new_agent('gamma');u.connect((a,0),(b,0));self.assertTrue(u.active_pairs());u.step();self.assertEqual(u.tick,1)
    def test_active_aux_packet_release_no_seed_change(self):
        r=aux_packet('gamma',('gamma','gamma'),((0,2),));self.assertEqual(r['native_rewrites'],1);self.assertTrue(r['dock_released']);self.assertTrue(r['seed_interior_unchanged'])
    def test_delta_aux_packet_locks_dock(self):
        r=aux_packet('delta',('gamma','gamma'),((0,2),));self.assertEqual(r['native_rewrites'],1);self.assertFalse(r['dock_released'])
    def test_same_immutable_principal_consumed(self):
        r=fixed_principal_control();self.assertTrue(r['original_gate_consumed']);self.assertFalse(r['same_gate_address_can_be_reused'])
    def test_repeated_gamma_aux_is_not_memory(self):
        r=repeat_aux_pulses(64);self.assertTrue(r['fixed_dock_reused']);self.assertTrue(r['seed_interior_identical']);self.assertFalse(r['root_readout_stored_messages'])
    def test_repeated_aux_replay(self):
        self.assertEqual(replay_fixed_aux(repeat_aux_pulses(12,trace=True)),12)
    def test_principal_replay(self):
        self.assertEqual(replay_principal(fixed_principal_control()),4)
    def test_exhaustive_three_agent_design_count(self):
        self.assertEqual(survey()['counts']['two_branch_designs'],3056)
    def test_no_original_seed_changes(self):
        self.assertEqual(survey()['counts'].get('seed_changed',0),0)
    def test_no_two_symbol_reusable_fixed_aux_success(self):
        self.assertEqual(survey()['counts'].get('both_branches_release_fixed_port',0),0)
    def test_dormant_packets_have_no_native_activity(self):
        r=aux_packet('gamma',('gamma','delta'),());self.assertFalse(r['packet_active_before_contact']);self.assertEqual(r['native_rewrites'],0)

if __name__=='__main__':unittest.main()
