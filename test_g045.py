"""G-045 focused tests. Run: python -m unittest -q test_g045"""
from __future__ import annotations
import hashlib
import itertools
import unittest
from pathlib import Path
from genesis_kernel import Universe
import g045_pointer as unary
import g045_binary_pointer as binary
import g045_verify_package as audit


class TestG045Foundations(unittest.TestCase):
    def test_unmodified_original_kernel(self):
        self.assertEqual(unary.KERNEL_SHA,'67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
        self.assertEqual(unary.KERNEL_SHA,binary.KERNEL_SHA)
    def test_seed_preactivation_denied(self):
        for symbol in unary.SYMS:
            u,_=unary.seed_chain(9,symbol=symbol)
            self.assertEqual(u.active_pairs(),[])
    def test_binary_seed_preactivation_denied(self):
        for n in (1,2,8,16):
            u,_=binary.build(n)
            self.assertFalse(u.active_pairs())
    def test_unary_initial_sizes(self):
        for k in (1,2,4,16):
            u,_=unary.seed_chain(k)
            self.assertEqual(len(u.agents),2*k+2)
    def test_binary_initial_sizes(self):
        for k in (1,2,4,16):
            u,_=binary.build(k)
            self.assertEqual(len(u.agents),4*k+2)
    def test_root_survives(self):
        for s in 'GD':
            u,r=binary.build(1)
            self.assertIn(r['root'],u.agents)
    def test_packet_dormant(self):
        for bit in binary.SYMS:
            u,_=binary.build(1)
            binary.packet(u,bit)
            self.assertFalse(u.active_pairs())
    def test_unary_packet_dormant(self):
        for sym in unary.SYMS:
            u,_=unary.seed_chain(1,symbol=sym)
            unary.make_packet(u,sym,sym,unary.canonical_shape(sym))
            self.assertFalse(u.active_pairs())
    def test_symbol_input_rejection(self):
        with self.assertRaises(ValueError):binary.run('GX')
        with self.assertRaises(ValueError):binary.run('')
        with self.assertRaises(ValueError):unary.seed_chain(1,symbol='epsilon')
    def test_zero_length_rejection(self):
        with self.assertRaises(ValueError):binary.build(0)
        with self.assertRaises(ValueError):unary.seed_chain(0)
    def test_future_register_unwritten(self):
        u,r=binary.build(3)
        for i in range(3):self.assertEqual(binary.read_bit(u,r[f'register_{i}']),'?')
    def test_original_counts_after_long_unary(self):
        d=unary.chain_run('G'*64)
        self.assertEqual((d['initial_agents'],d['terminal_agents'],d['native_rewrites']),(130,2,128))
    def test_binary_regression_clean(self):
        x=binary.run('GDGGDDGD')
        self.assertEqual(x['output_code'],'GDGGDDGD')
        self.assertEqual(x['accepted'],8)


class TestG045UnaryPointer(unittest.TestCase):
    def test_gamma_causal_two_rewrites(self):
        d=unary.chain_run('G',trace=True)
        self.assertTrue(d['completed_all'])
        self.assertEqual(d['stages'][0]['native_steps'],2)
        self.assertEqual([e['rule'] for e in d['stages'][0]['native_events']],['gamma-gamma','gamma-gamma'])
    def test_delta_causal_two_rewrites(self):
        d=unary.chain_run('D',seed_symbol='delta',trace=True)
        self.assertTrue(d['completed_all'])
        self.assertEqual(d['stages'][0]['native_steps'],2)
        self.assertEqual([e['rule'] for e in d['stages'][0]['native_events']],['delta-delta','delta-delta'])
    def test_opposite_gamma_gate_locks(self):
        x=unary.controls(symbol='gamma')['opposite_symbol']
        self.assertEqual(x['pointer_after']['class'],'principal')
        self.assertFalse(x['pointer_after']['ready'])
    def test_opposite_delta_gate_locks(self):
        x=unary.controls(symbol='delta')['opposite_symbol']
        self.assertEqual(x['pointer_after']['class'],'principal')
    def test_unary_sham_zero_rewrites(self):
        for s in unary.SYMS:
            x=unary.controls(symbol=s)
            self.assertEqual(x['sham']['native_steps'],0)
            self.assertTrue(x['sham']['pointer_unchanged'])
    def test_unary_decoy_not_routing(self):
        for s in unary.SYMS:
            x=unary.controls(symbol=s)
            self.assertEqual(x['disconnected_activity']['native_steps'],1)
            self.assertTrue(x['disconnected_activity']['pointer_unchanged'])
    def test_law_table_48(self):
        t=unary.local_rule_table()
        self.assertEqual(len(t),48)
        self.assertEqual(sum(x['principal_locked'] for x in t),36)
    def test_mixed_active_rule_is_locking(self):
        t=unary.local_rule_table()
        self.assertTrue(all(x['principal_locked'] for x in t if x['rule']=='gamma-delta'))
    def test_erasure_active_rule_is_locking(self):
        t=unary.local_rule_table()
        self.assertTrue(all(x['principal_locked'] for x in t if 'epsilon' in x['rule']))
    def test_same_symbol_can_transfer_aux(self):
        t=unary.local_rule_table()
        self.assertEqual(sum(x['pointer_class']=='auxiliary' for x in t),8)
    def test_packet_geometry_complete(self):
        x=unary.bounded_packet_survey()
        self.assertEqual(x['matchings_per_helper'],26)
        self.assertEqual(x['count']['designs'],104)
        self.assertEqual(x['count']['opposite_principal_lock'],104)
    def test_packet_direct_binary_failure(self):
        x=unary.bounded_packet_survey()
        self.assertEqual(x['count'].get('both_handoffs',0),0)
        self.assertEqual(x['count'].get('both_pointer_ready',0),0)
    def test_binary_prefix_failure(self):
        x=unary.binary_survey(8)
        self.assertEqual(x['per_fixed_seed']['gamma']['full_handoff'],1)
        self.assertEqual(x['per_fixed_seed']['delta']['full_handoff'],1)
    def test_unary_invariance(self):
        x=unary.invariance_survey(depth=4,renaming_seeds=4)
        self.assertEqual(x['relabel_checks'],8)
        self.assertEqual(x['schedule_checks'],6)
    def test_unary_no_native_births(self):
        for s,w in (('gamma','G'),('delta','D')):
            x=unary.chain_run(w*16,seed_symbol=s)
            self.assertTrue(x['completed_all'])
            self.assertEqual(x['native_births'],0)


class TestG045BinaryPointer(unittest.TestCase):
    def test_binary_one_stage_two_symbols(self):
        for c in 'GD':
            x=binary.run(c)
            self.assertEqual(x['output_code'],c)
            self.assertEqual(x['native_rewrites'],3)
    def test_fixed_header_variable_payload(self):
        a=binary.run('G',trace=True)['stages'][0]
        b=binary.run('D',trace=True)['stages'][0]
        self.assertEqual([x['rule'] for x in a['native_events']],['gamma-gamma']*3)
        self.assertEqual([x['rule'] for x in b['native_events']],['gamma-gamma','gamma-gamma','gamma-delta'])
    def test_root_pointer_same_under_bit_flip(self):
        a=binary.run('G')['stages'][0]
        b=binary.run('D')['stages'][0]
        self.assertEqual(a['root_after'],b['root_after'])
        self.assertNotEqual(a['register_after'],b['register_after'])
    def test_host_does_not_write_register(self):
        for bit in 'GD':
            s=binary.run(bit,trace=True)['stages'][0]
            self.assertFalse(s['register_changed_by_host_contact'])
            self.assertTrue(s['register_changed_by_native'])
    def test_native_births_match_delta_count(self):
        x=binary.run('GDGGDDGD')
        self.assertEqual(x['native_births'],4*'GDGGDDGD'.count('D'))
    def test_initial_gate_is_consumed_each_step(self):
        x=binary.run('GGD',trace=True)
        for i,step in enumerate(x['stages']):
            self.assertNotIn(step['host_target_id'],dict(x['final_state']['agents']))
    def test_future_registers_unchanged_during_previous_inputs(self):
        x=binary.run('GDGG',trace=True)
        for i,s in enumerate(x['stages']):
            if i+1<len(x['stages']):
                nxt=x['roles'][f'register_{i+1}']
                u=Universe.from_state(s['after_state'])
                self.assertEqual(binary.read_bit(u,nxt),'?')
    def test_prev_register_survives_following_messages(self):
        x=binary.run('GDGD',trace=True)
        u=Universe.from_state(x['final_state'])
        self.assertEqual(''.join(binary.read_bit(u,x['roles'][f'register_{i}']) for i in range(4)),'GDGD')
    def test_exact_256_distinct_words(self):
        x=binary.exhaustive(8)
        self.assertEqual(x['distinct_codes'],256)
        self.assertEqual(x['stats']['completed'],256)
    def test_long_64_alternating(self):
        x=binary.run('GD'*32)
        self.assertEqual(x['accepted'],64)
        self.assertEqual(x['native_rewrites'],192)
        self.assertEqual(x['native_births'],128)
    def test_all_gamma_agent_account(self):
        x=binary.run('G'*16)
        self.assertEqual(x['terminal_agents'],18)
    def test_all_delta_agent_account(self):
        x=binary.run('D'*16)
        self.assertEqual(x['terminal_agents'],82)
    def test_no_contact_control(self):
        x=binary.controls()['no_contact']
        self.assertEqual(x['native_rewrites'],0)
        self.assertTrue(x['root_unchanged'] and x['register_unchanged'])
    def test_decoy_control(self):
        x=binary.controls()['disconnected_contact']
        self.assertEqual(x['native_rewrites'],1)
        self.assertTrue(x['root_unchanged'] and x['register_unchanged'])
    def test_binary_invariance(self):
        x=binary.invariance(depth=6,seeds=4)
        self.assertEqual(x['relabel_checks'],16)
        self.assertEqual(x['scheduling_checks'],12)
    def test_no_fixed_dock_claim(self):
        x=binary.run('GD')
        self.assertFalse(x['fixed_external_dock'])
        self.assertTrue(x['host_dereferences_root_pointer'])
    def test_prebuilt_next_gates_and_registers(self):
        x=binary.run('GDGG')
        self.assertEqual(x['prebuilt_next_gates'],4)
        self.assertEqual(x['prebuilt_registers'],4)
    def test_readout_classes(self):
        g=binary.run('G')['stages'][0]['register_after']
        d=binary.run('D')['stages'][0]['register_after']
        self.assertEqual(g['status'],'free')
        self.assertEqual(d['peer_port'],0)
        self.assertEqual(d['symbol'],'delta')
    def test_stable_root_agent(self):
        x=binary.run('DGGD',trace=True)
        self.assertIn(x['root_id'],dict(x['final_state']['agents']))
    def test_counterfactual_readout_only_rewritten(self):
        x=binary.controls()
        self.assertEqual(x['counterfactual_G']['output_code'],'G')
        self.assertEqual(x['counterfactual_D']['output_code'],'D')


class TestG045Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        cls.unary=json.loads((unary.ROOT/'g045_pointer_results.json').read_text())
        cls.binary=json.loads((binary.ROOT/'g045_binary_results.json').read_text())
    def test_unary_gamma_replay(self):
        self.assertEqual(audit.replay_chain(self.unary['gamma_16']),32)
    def test_unary_delta_replay(self):
        self.assertEqual(audit.replay_chain(self.unary['delta_16']),32)
    def test_unary_relabel_replay(self):
        self.assertEqual(audit.replay_chain(self.unary['gamma_relabel_8']),16)
    def test_binary_replay(self):
        self.assertEqual(audit.replay_binary(self.binary['witness']),24)
    def test_binary_relabel_replay(self):
        self.assertEqual(audit.replay_binary(self.binary['relabel_witness']),24)
    def test_binary_schedule_replay(self):
        self.assertEqual(audit.replay_binary(self.binary['schedule_witness']),24)
    def test_binary_control_replay(self):
        self.assertEqual(audit.replay_binary_controls(self.binary['controls']),7)
    def test_unary_control_replay(self):
        self.assertGreater(audit.replay_controls(self.unary['gamma_controls'],'gamma'),1)
    def test_integrity_verifier_source_present(self):
        self.assertTrue((unary.ROOT/'g045_verify_package.py').is_file())
    def test_event_hash_tampering_is_detected(self):
        x=self.binary['witness']['stages'][0]
        u=Universe.from_state(x['contacted_state'])
        import copy
        e=copy.deepcopy(x['native_events'])
        e[0]['after_hash']='0'*64
        with self.assertRaises(AssertionError):audit.replay_native(u,e)


for symbol,character in [('gamma','G'),('delta','D')]:
    for n in (2,3,4,5,6,7,8,16):
        def check(self,symbol=symbol,character=character,n=n):
            x=unary.chain_run(character*n,seed_symbol=symbol)
            self.assertTrue(x['completed_all'])
            self.assertEqual(x['pointer_handoffs'],n)
            self.assertEqual(x['native_rewrites'],2*n)
        setattr(TestG045UnaryPointer,f'test_unary_{symbol}_{n}',check)

for word in ('GGG','GGD','GDG','GDD','DGG','DGD','DDG','DDD'):
    def check(self,word=word):
        x=binary.run(word)
        self.assertEqual(x['output_code'],word)
        self.assertEqual(x['accepted'],len(word))
        self.assertEqual(x['native_rewrites'],3*len(word))
    setattr(TestG045BinaryPointer,f'test_three_word_{word}',check)

if __name__=='__main__':unittest.main()
