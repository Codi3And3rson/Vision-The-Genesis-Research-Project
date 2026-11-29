"""G-048 closed-net, native-born internal carrier tests (stdlib unittest)."""
import copy
import json
import unittest
from genesis_kernel import Universe, digest
from g016_port import token
from g048_endogenous import (SYMBOLS,KERNEL_SHA,initial,observe,forward_observe,
                             advance,run,exhaustive,no_source_control,
                             disconnected_control,fuel_control,relabel_and_schedule,study)
from g048_verify_package import replay,verify

class InitialConstruction(unittest.TestCase):
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):initial('')
    def test_bad_symbols_rejected(self):
        with self.assertRaises(ValueError):initial('GX')
    def test_nonstring_rejected(self):
        with self.assertRaises(ValueError):initial(('G',))
    def test_founding_symbols_only(self):
        u,_=initial('GD');self.assertTrue(set(u.agents.values())<=set(('gamma','delta','epsilon')))
    def test_one_initial_active_pair_per_message(self):
        for n in (1,2,8,16):
            u,_=initial('G'*n);self.assertEqual(len(u.active_pairs()),n)
    def test_four_agents_per_message(self):
        u,_=initial('GDDGG');self.assertEqual(len(u.agents),20)
    def test_six_agents_per_relay_message(self):
        u,_=initial('GDDGG',relay=True);self.assertEqual(len(u.agents),30)
    def test_both_symbols_initial_same_observation(self):
        a,ra=initial('G');b,rb=initial('D')
        self.assertEqual(token(a,(ra['register_0'],1)),token(b,(rb['register_0'],1)))
    def test_receiver_principal_not_initially_active(self):
        u,r=initial('GDD')
        for i in range(3):
            self.assertNotIn(r[f'receiver_{i}'],sum(([x,y] for x,y in u.active_pairs()),[]))
    def test_different_sender_side_preprogrammed(self):
        a,ra=initial('G');b,rb=initial('D')
        self.assertEqual(a.wires[(ra['receiver_0'],0)],(ra['sender_delta_0'],1))
        self.assertEqual(b.wires[(rb['receiver_0'],0)],(rb['sender_gamma_0'],1))
    def test_init_quiescent_when_source_absent(self):
        u,_=initial('G',active=False);self.assertFalse(u.active_pairs())
    def test_init_unconnected_sender_not_receiver(self):
        u,r=initial('G',connected=False)
        self.assertNotIn((r['receiver_0'],0),u.wires)

class NativeMessageBirth(unittest.TestCase):
    def test_sender_produces_new_agent_four_births(self):
        u,_=initial('G');old=u.next_id
        self.assertEqual(u.step()['rule'],'gamma-delta')
        self.assertEqual(u.next_id-old,4)
    def test_gamma_born_partner_reaches_receiver(self):
        u,r=initial('G');old=u.next_id
        u.step()
        pair=u.active_pairs()[0]
        self.assertIn(r['receiver_0'],pair)
        carrier=next(x for x in pair if x!=r['receiver_0'])
        self.assertGreaterEqual(carrier,old)
        self.assertEqual(u.agents[carrier],'gamma')
    def test_delta_born_partner_reaches_receiver(self):
        u,r=initial('D');old=u.next_id
        u.step()
        pair=u.active_pairs()[0]
        self.assertIn(r['receiver_0'],pair)
        carrier=next(x for x in pair if x!=r['receiver_0'])
        self.assertGreaterEqual(carrier,old)
        self.assertEqual(u.agents[carrier],'delta')
    def test_same_readout_before_sender_reaction(self):
        for w in 'GD':
            u,r=initial(w)
            self.assertEqual(observe(u,r['register_0']),'?')
    def test_same_readout_after_first_reaction(self):
        for w in 'GD':
            u,r=initial(w);u.step()
            self.assertEqual(observe(u,r['register_0']),'?')
    def test_after_receiver_reaction_gamma(self):
        u,r=initial('G');u.step();u.step()
        self.assertEqual(observe(u,r['register_0']),'G')
    def test_after_receiver_reaction_delta(self):
        u,r=initial('D');u.step();u.step()
        self.assertEqual(observe(u,r['register_0']),'D')
    def test_gamma_requires_two_native_rewrites(self):
        self.assertEqual(run('G')['native_rewrites'],2)
    def test_delta_requires_two_native_rewrites(self):
        self.assertEqual(run('D')['native_rewrites'],2)
    def test_sender_and_receiver_counts(self):
        r=run('GGDDGGD')
        self.assertEqual(r['native_rule_count_by_stage'],{'sender':7,'receiver':7})
    def test_native_born_carriers_all(self):
        r=run('GDGGDDGD')
        self.assertEqual(len(r['delivered_carriers']),8)
        for d in r['delivered_carriers']:
            self.assertEqual(d['carrier_symbol'],SYMBOLS['GDGGDDGD'[d['index']]])
            self.assertGreaterEqual(d['native_born_carrier_id'],r['initial_next_id'])
    def test_receiver_consumed_after_reaction(self):
        w=run('GD',trace=True)
        for i in range(2):
            self.assertNotIn(w['roles'][f'receiver_{i}'],{int(a) for a,_ in w['final_state']['agents']})
    def test_no_host_contacts(self):
        r=run('DDGG')
        self.assertTrue(r['no_host_actions_after_initialization'])
        self.assertTrue(r['no_new_packets_or_external_contacts_during_execution'])
    def test_initial_agent_resource_accounting(self):
        r=run('GDGG')
        self.assertEqual(r['initial_agents'],16)
        self.assertEqual(r['seed_capacity'],64)
    def test_fuel_decrements_with_rewrites(self):
        r=run('GDDD')
        self.assertEqual(r['initial_fuel']-r['remaining_fuel'],r['native_rewrites'])
    def test_init_word_preencoded(self):
        r=run('GD')
        self.assertEqual(r['initial_word_preencoded_by_host'],'GD')

class ClosedNetHistories(unittest.TestCase):
    def test_four_two_symbol_words(self):
        for w in ('GG','GD','DG','DD'):
            with self.subTest(w=w):self.assertEqual(run(w)['recorded_word'],w)
    def test_all_eight_words(self):
        r=exhaustive()
        self.assertEqual(r['histories'],256)
        self.assertEqual(r['distinct_terminal_readouts'],256)
    def test_all_8_words_16_rewrites(self):
        self.assertEqual(exhaustive()['rewrites_distribution'],{'16':256})
    def test_long_64_binary(self):
        w='GD'*32;r=run(w)
        self.assertEqual(r['recorded_word'],w)
        self.assertEqual(r['native_rewrites'],128)
    def test_scheduling_max(self):
        self.assertEqual(run('GGDDGD',scheduler='max')['recorded_word'],'GGDDGD')
    def test_scheduling_random(self):
        self.assertEqual(run('GDGDGD',scheduler='random',seed=313)['recorded_word'],'GDGDGD')
    def test_relabeling(self):
        self.assertEqual(run('GDGD',relabel_seed=22)['recorded_word'],'GDGD')
    def test_bad_scheduler(self):
        with self.assertRaises(ValueError):run('G',scheduler='bad')
    def test_unchanged_prior_written_bits_at_terminal(self):
        r=run('DGGDDDGG',trace=True)
        self.assertEqual(r['recorded_word'],'DGGDDDGG')
    def test_no_host_after_start_in_results(self):
        self.assertEqual(exhaustive()['host_contacts_after_init'],0)
        self.assertEqual(exhaustive()['host_packet_allocations_after_init'],0)

class ConditionalForwarding(unittest.TestCase):
    def test_gamma_not_forwarded_by_additional_reaction(self):
        r=run('G',relay=True)
        self.assertEqual(r['native_forwarding_reaction_count'],0)
        self.assertEqual(r['native_rewrites'],2)
    def test_delta_causes_third_native_reaction(self):
        r=run('D',relay=True)
        self.assertEqual(r['native_forwarding_reaction_count'],1)
        self.assertEqual(r['native_rewrites'],3)
    def test_gamma_downstream_idle(self):
        u,roles=initial('G',relay=True)
        advance(u,roles,expected_word='G')
        self.assertEqual(forward_observe(u,roles['downstream_register_0']),'idle')
    def test_delta_downstream_changed(self):
        u,roles=initial('D',relay=True)
        advance(u,roles,expected_word='D')
        self.assertEqual(forward_observe(u,roles['downstream_register_0']),'D')
    def test_three_rewrites_per_delta(self):
        r=run('DDDD',relay=True)
        self.assertEqual(r['native_rewrites'],12)
    def test_two_rewrites_per_gamma(self):
        r=run('GGGG',relay=True)
        self.assertEqual(r['native_rewrites'],8)
    def test_mixed_rewrites(self):
        w='GGDDGD';r=run(w,relay=True)
        self.assertEqual(r['native_rewrites'],2*len(w)+w.count('D'))
    def test_all_eight_relay(self):
        r=exhaustive(relay=True)
        self.assertEqual(r['distinct_terminal_readouts'],256)
        self.assertEqual(r['total_native_rewrites'],5120)
    def test_long_64_relay(self):
        r=run('GD'*32,relay=True)
        self.assertEqual(r['native_rewrites'],160)
        self.assertEqual(r['native_forwarding_reaction_count'],32)
        self.assertEqual(r['relay_observations'],'GD'*32)
    def test_terminal_capacity_is_preallocated(self):
        r=run('D'*8,relay=True)
        self.assertEqual(r['initial_agents'],48)
        self.assertEqual(r['native_rewrites'],24)
        self.assertEqual(r['terminal_agents'],96)
    def test_relabel_schedule_controls(self):
        c=relabel_and_schedule()
        self.assertEqual(c['relabel_cases'],72)
        self.assertEqual(c['scheduler_cases'],24)

class CausalityAndVerification(unittest.TestCase):
    def test_no_source_no_delivery(self):
        self.assertEqual(no_source_control()['readout'],'?')
    def test_disconnected_source_no_delivery(self):
        r=disconnected_control()
        self.assertEqual(r['native_rewrites'],1)
        self.assertTrue(r['receiver_unchanged'])
    def test_one_fuel_rewrite_not_enough(self):
        self.assertTrue(fuel_control()['fuel_exhaustion_observed'])
    def test_event_list_only_native_rules(self):
        r=run('GD',trace=True)
        self.assertTrue(all(e['native_rule'] in ('gamma-delta','gamma-gamma','delta-delta') for e in r['native_events']))
    def test_unrevised_state_restore(self):
        r=run('DGD',trace=True)
        u=Universe.from_state(r['initial_state'])
        self.assertEqual(u.tick,0)
        self.assertEqual(len(u.active_pairs()),3)
    def test_hash_chain(self):
        r=run('DD',trace=True)
        self.assertEqual(r['native_events'][-1]['after_sha256'],r['final_state_sha256'])
    def test_literal_replay(self):
        r=run('DGGDDGG',relay=True,trace=True)
        self.assertEqual(replay(r),r['native_rewrites'])
    def test_literal_replay_rejects_tampered_hash(self):
        r=run('GD',relay=True,trace=True)
        bad=copy.deepcopy(r);bad['native_events'][0]['after_sha256']='0'*64
        with self.assertRaises(AssertionError):replay(bad)
    def test_literal_replay_rejects_tampered_pair(self):
        r=run('GD',relay=True,trace=True)
        bad=copy.deepcopy(r);bad['native_events'][0]['pair']=[9,10]
        with self.assertRaises((AssertionError,KeyError)):replay(bad)
    def test_complete_study(self):
        s=study();self.assertEqual(s['release'],'G-048')
        self.assertFalse(s['spontaneous_unbounded_communication_proven'])
    def test_archive_verification(self):
        s=verify(False);self.assertTrue(s['finite_internal_delivery_demonstrated'])
    def test_archive_full_recomputation(self):
        s=verify(True);self.assertTrue(s['full_recomputation'])

if __name__=='__main__':unittest.main()

from g048_endogenous import initial_serial, run_serial
from g048_verify_package import replay_serial

class SerialEndogenousRelay(unittest.TestCase):
    def test_one_initial_source_active(self):
        for n in (1,4,64):
            u,_=initial_serial('D',n)
            self.assertEqual(len(u.active_pairs()),1)
    def test_first_gamma_stops(self):
        self.assertEqual(run_serial('G',8)['native_rewrites'],2)
    def test_first_delta_reaches_every_stage(self):
        self.assertEqual(run_serial('D',8)['observations'],'D'*8)
    def test_delta_64_reaches_every_stage(self):
        x=run_serial('D',64)
        self.assertEqual(x['native_rewrites'],128)
        self.assertEqual(x['observations'],'D'*64)
    def test_gamma_64_dormant_downstream(self):
        x=run_serial('G',64)
        self.assertEqual(x['native_rewrites'],2)
        self.assertEqual(x['observations'],'G'+'?'*63)
    def test_preconstructed_serial_resource_linear(self):
        x=run_serial('D',64)
        self.assertEqual(x['initial_agents'],193)
        self.assertEqual(x['final_agents'],449)
    def test_serial_no_postinit_host_actions(self):
        self.assertTrue(run_serial('D',7)['no_host_actions_after_initialization'])
    def test_serial_relabel(self):
        self.assertEqual(run_serial('D',16,relabel_seed=21)['observations'],'D'*16)
    def test_serial_native_replay(self):
        w=run_serial('D',16,trace=True)
        self.assertEqual(replay_serial(w),32)
    def test_serial_replay_rejects_hash_mutation(self):
        w=run_serial('D',8,trace=True)
        altered=copy.deepcopy(w);altered['events'][1]['after_sha256']='0'*64
        with self.assertRaises(AssertionError):replay_serial(altered)
    def test_serial_replay_rejects_pair_mutation(self):
        w=run_serial('D',8,trace=True)
        altered=copy.deepcopy(w);altered['events'][1]['pair']=[999,1000]
        with self.assertRaises(AssertionError):replay_serial(altered)
    def test_serial_bad_parameters(self):
        with self.assertRaises(ValueError):initial_serial('X',3)
        with self.assertRaises(ValueError):initial_serial('G',0)

from g048_endogenous import serial_no_source_control,serial_fuel_control

class SerialNegativeControls(unittest.TestCase):
    def test_serial_no_initial_active_source(self):
        self.assertEqual(serial_no_source_control(8)['native_rewrites'],0)
    def test_serial_without_trigger_remains_unread(self):
        self.assertEqual(serial_no_source_control(8)['observations'],'?'*8)
    def test_serial_fuel_exhaustion_blocks_delivery(self):
        self.assertTrue(serial_fuel_control(8)['failed_on_fuel_exhaustion'])
    def test_serial_fuel_exhaustion_no_readouts(self):
        self.assertEqual(serial_fuel_control(8)['observations'],'?'*8)
