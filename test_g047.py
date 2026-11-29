"""G-047 source-level tests; intentionally distinct from package metadata checks."""
import copy
import hashlib
import json
import unittest
from genesis_kernel import Universe
from g045_binary_pointer import build,packet,root_target,read_bit,KERNEL_SHA
from g047_service import (ROOT,SERVICE_ADDRESS,BoundaryToken,BoundaryUnavailable,
    native_with_observer,run_service,frozen_token_control,no_contact_control,
    wrong_root_control,enumerate_words,compare_all_eight,comparison,relabel_and_schedule,study)
from g047_verify_package import replay,verify

class BoundaryTokenTests(unittest.TestCase):
    def setUp(self):
        self.u,self.r=build(3)
        self.root=self.r['root']
        self.token=BoundaryToken.register(self.u,self.root)

    def test_name_is_stable(self):
        self.assertEqual(self.token.address,SERVICE_ADDRESS)

    def test_name_is_not_native_agent(self):
        self.assertNotIn(SERVICE_ADDRESS,self.u.agents)

    def test_initial_target_is_free(self):
        self.assertEqual(self.token.ready_port,(self.r['gate_0'],0))

    def test_registration_does_not_change_state(self):
        x=build(3)[0].state()
        self.assertEqual(self.u.state(),x)

    def test_registration_requires_root(self):
        with self.assertRaises(BoundaryUnavailable):BoundaryToken.register(self.u,9999)

    def test_reject_wrong_address(self):
        with self.assertRaises(BoundaryUnavailable):self.token.resolve(self.u,'a different service')

    def test_reject_empty_registration(self):
        with self.assertRaises(ValueError):BoundaryToken.register(self.u,self.root,'')

    def test_observe_does_not_change_universe(self):
        st=self.u.state();self.token.observe(self.u)
        self.assertEqual(st,self.u.state())

    def test_pointer_transient_during_native_rewrites(self):
        m,p,b=packet(self.u,'delta');self.u.connect((m,0),self.token.resolve(self.u,SERVICE_ADDRESS))
        pair=self.u.active_pairs()[0]
        self.u.rewrite(*pair);self.token.observe(self.u)
        self.assertIsNone(self.token.ready_port)
        self.assertIsNotNone(self.token.peer)
        self.u.rewrite(*self.u.active_pairs()[0]);self.token.observe(self.u)
        self.assertEqual(self.token.ready_port,(self.r['gate_1'],0))

    def test_token_not_a_native_rewrite(self):
        self.token.observe(self.u)
        self.assertEqual(self.u.tick,0)

    def test_frozen_port_rejects_consumed_owner(self):
        result=frozen_token_control('DG')
        self.assertTrue(result['second_contact_rejected'])

    def test_unwired_root_control(self):
        self.assertTrue(wrong_root_control()['unwired_anchor_rejected'])

    def test_environment_proxy_is_external(self):
        self.assertIsNone(self.u.state().get('boundary_tokens'))

class MessageTests(unittest.TestCase):
    def test_one_gamma(self):
        self.assertEqual(run_service('G')['output_code'],'G')

    def test_one_delta(self):
        self.assertEqual(run_service('D')['output_code'],'D')

    def test_two_symbol_order(self):
        for w in ('GG','GD','DG','DD'):
            with self.subTest(w=w):self.assertEqual(run_service(w)['output_code'],w)

    def test_readout_is_binary(self):
        for w in ('GDDGGDGG','DGDGDGDG'):
            self.assertEqual(run_service(w)['output_code'],w)

    def test_both_symbols_cause_three_native_rewrites(self):
        for w in ('G','D'):
            self.assertEqual(run_service(w)['native_rewrites'],3)

    def test_8bit_capacity(self):
        x=run_service('GDGGDDGD')
        self.assertEqual(x['prebuilt_gates'],9)
        self.assertEqual(x['prebuilt_registers'],8)

    def test_long_mixed_64(self):
        x=run_service('GD'*32)
        self.assertEqual(x['native_rewrites'],192)
        self.assertEqual(x['output_code'],'GD'*32)
        self.assertEqual(x['prebuilt_seed_agents'],258)

    def test_client_address_does_not_change(self):
        x=run_service('DDGDGGDG')
        self.assertEqual({s['client_address'] for s in x['stages']},{SERVICE_ADDRESS})

    def test_physical_agent_changes(self):
        x=run_service('GGDGDGDD')
        ids=[s['environment_contact_target'][0] for s in x['stages']]
        self.assertEqual(len(ids),len(set(ids)))

    def test_contacts_are_host_operations(self):
        self.assertTrue(all(s['host_packet_contact'] for s in run_service('GDGG')['stages']))

    def test_native_born_count(self):
        x=run_service('GDGGDDGD')
        self.assertEqual(x['native_births'],4*'GDGGDDGD'.count('D'))

    def test_event_observer_count(self):
        x=run_service('GDGD')
        self.assertEqual(x['environment_root_edge_reads'],3*4+1)
        self.assertEqual(x['environment_peer_changes'],2*4)

    def test_packet_is_quiescent_before_contact(self):
        u,r=build(1)
        packet(u,'delta')
        self.assertFalse(u.active_pairs())

    def test_prior_registers_preserved(self):
        x=run_service('GDGDGGDD',trace=True)
        regs=x['roles']
        for i,step in enumerate(x['stages']):
            u=Universe.from_state(step['after_state'])
            self.assertEqual(''.join(read_bit(u,regs[f'register_{j}']) for j in range(i+1)),x['input_word'][:i+1])

    def test_wrong_binary_symbols_rejected(self):
        for s in ('','A','GX','D G'):
            with self.subTest(s=s),self.assertRaises(ValueError):run_service(s)

    def test_no_contact_cannot_write_memory(self):
        for s in ('gamma','delta'):
            self.assertEqual(no_contact_control(s)['register_readout'],'?')

    def test_reference_matches_gamma(self):
        self.assertTrue(comparison('G')['identical_native_terminal_state'])

    def test_reference_matches_delta(self):
        self.assertTrue(comparison('D')['identical_native_terminal_state'])

    def test_reference_matches_mixed(self):
        self.assertTrue(comparison('GDGGDDGD')['same_physical_contacts'])

    def test_schedule_choices(self):
        for scheduler in ('min','max','random'):
            self.assertEqual(run_service('GDGGDDGD',scheduler=scheduler)['output_code'],'GDGGDDGD')

    def test_invalid_schedule(self):
        with self.assertRaises(ValueError):run_service('G',scheduler='unknown')

    def test_agent_relabeling(self):
        for seed in (0,1,19):self.assertEqual(run_service('DGDGDG',relabel_seed=seed)['output_code'],'DGDGDG')

class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive=json.loads((ROOT/'g047_service_results.json').read_text())

    def test_kernel_hash(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)

    def test_exhaustive_result(self):
        self.assertEqual(self.archive['exhaustive_eight']['distinct_terminal_vectors'],256)

    def test_equivalence_result(self):
        self.assertEqual(self.archive['g045_equivalence_eight']['terminal_state_hashes_equal'],256)

    def test_relabel_results(self):
        self.assertEqual(self.archive['relabel_scheduler'],{'relabel_cases':24,'scheduler_cases':12})

    def test_single_witness_replay(self):
        self.assertEqual(replay(self.archive['witness']),24)

    def test_second_witness_replay(self):
        self.assertEqual(replay(self.archive['second_witness']),48)

    def test_native_event_tampering(self):
        bad=copy.deepcopy(self.archive['witness'])
        bad['stages'][0]['native_events'][0]['after_hash']='0'*64
        with self.assertRaises(AssertionError):replay(bad)

    def test_host_binding_tampering(self):
        bad=copy.deepcopy(self.archive['witness'])
        bad['stages'][0]['environment_contact_target'][0]=9999
        with self.assertRaises(AssertionError):replay(bad)

    def test_missing_environment_retarget(self):
        self.assertTrue(self.archive['frozen_token']['external_observer_needed'])

    def test_native_only_claim_remains_false(self):
        self.assertFalse(self.archive['native_only_strict_fixed_port_service'])
        self.assertFalse(self.archive['native_unbounded_autonomy_demonstrated'])

    def test_release_manifest(self):
        r=verify()
        self.assertEqual(r['inherited_G046_files_unchanged'],459)
        self.assertEqual(r['native_rewrites_independently_replayed'],72)

if __name__=='__main__':unittest.main()
