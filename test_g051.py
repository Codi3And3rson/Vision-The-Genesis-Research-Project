"""Reproducibility/causality tests for the G-051 two-stage witnesses."""
import copy
import itertools
import unittest
from genesis_kernel import Universe, digest
from g016_port import token
from g051_composition import (WORDS,COUPLED_EDGES,EXPECTED_CASCADE,EXPECTED_DIRECT,
                              INITIAL_OUTPUT,initialize,run,controls,robustness,output_bit)

class G051Tests(unittest.TestCase):
    def test_primary_truth_table(self):
        self.assertEqual({w:run(w)['terminal_bit'] for w in WORDS},EXPECTED_CASCADE)
    def test_direct_truth_table(self):
        self.assertEqual({w:run(w,mode='direct')['terminal_bit'] for w in WORDS},EXPECTED_DIRECT)
    def test_primary_nand_formula(self):
        for w in WORDS:
            a,b,c=[int(x=='G') for x in w]
            self.assertEqual(int(EXPECTED_CASCADE[w]=='G'),int(not ((not (a and b)) and c)))
    def test_direct_is_not_canonical_composition(self):
        self.assertNotEqual(EXPECTED_DIRECT,EXPECTED_CASCADE)
        self.assertEqual(EXPECTED_DIRECT['GDG'],EXPECTED_CASCADE['GDG'])
        self.assertNotEqual(EXPECTED_DIRECT['GGG'],EXPECTED_CASCADE['GGG'])
    def test_same_initial_wiring(self):
        for mode in ('cascade','direct'):
            worlds=[initialize(w,mode=mode)[0].state() for w in WORDS]
            self.assertTrue(all(x['wires']==worlds[0]['wires'] for x in worlds))
    def test_initial_only_three_independent_symbols(self):
        for mode,variable in (('cascade',{2,6,9}),('direct',{2,3,6})):
            worlds=[initialize(w,mode=mode)[0] for w in WORDS]
            for agent in worlds[0].agents:
                if agent not in variable:
                    self.assertEqual(len({w.agents[agent] for w in worlds}),1)
            for agent in variable:
                self.assertEqual(len({w.agents[agent] for w in worlds}),2)
    def test_exact_agent_and_wire_count(self):
        for word in WORDS:
            u,_=initialize(word)
            self.assertEqual(len(u.agents),12)
            self.assertEqual(len(u.state()['wires']),13)
            self.assertEqual(u.active_pairs(),[(1,2)])
    def test_direct_agent_count(self):
        u,_=initialize('GGG',mode='direct')
        self.assertEqual(len(u.agents),8)
        self.assertEqual(len(u.state()['wires']),9)
    def test_primary_register_initial_same_for_all(self):
        for word in WORDS:
            u,r=initialize(word)
            self.assertEqual(token(u,(r['output_register'],1)),INITIAL_OUTPUT)
    def test_direct_register_initial_depends_on_c(self):
        self.assertNotEqual(run('GGG',mode='direct')['initial_observation'],
                            run('GGD',mode='direct')['initial_observation'])
    def test_five_generated_outputs(self):
        self.assertEqual(sum(run(w)['terminal_peer_native_born'] for w in WORDS),5)
    def test_three_intact_zero_defaults(self):
        for w in ('GDG','DGG','DDG'):
            r=run(w)
            self.assertEqual(r['terminal_bit'],'D')
            self.assertFalse(r['terminal_peer_native_born'])
            self.assertEqual(r['terminal_observation'],INITIAL_OUTPUT)
    def test_first_carrier_nand(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                r=run(w,mode=mode)
                self.assertEqual(len(r['first_receiver_events']),1)
                self.assertEqual(r['first_receiver_events'][0]['symbol'],
                                 {'GG':'delta','GD':'gamma','DG':'gamma','DD':'gamma'}[w[:2]])
    def test_first_carriers_all_native_born(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                e=run(w,mode=mode)['first_receiver_events'][0]
                self.assertTrue(e['born'])
                self.assertIsInstance(e['birth_event'],int)
                self.assertLess(e['birth_event'],e['event'])
    def test_second_input_consumed_all_eight(self):
        for w in WORDS:
            e=run(w)['third_input_events']
            self.assertEqual(len(e),1)
            self.assertTrue(e[0]['born'])
            self.assertLess(e[0]['birth_event'],e[0]['event'])
    def test_no_runtime_host_contacts(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                r=run(w,mode=mode)
                self.assertEqual(r['runtime_host_allocations'],0)
                self.assertEqual(r['runtime_host_connections'],0)
    def test_worlds_quiescent(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                self.assertEqual(run(w,mode=mode)['terminal_active_pairs'],[])
    def test_register_survives(self):
        for w in WORDS:
            r=run(w,trace=True)
            self.assertIn([12,'delta'],r['final_state']['agents'])
    def test_cascade_output_observations(self):
        for w in WORDS:
            r=run(w)
            self.assertEqual(r['terminal_observation']['status'],'linked')
            self.assertEqual(r['terminal_observation']['symbol'],
                             {'G':'gamma','D':'delta'}[EXPECTED_CASCADE[w]])
    def test_direct_terminal_peer_native_born_all(self):
        for w in WORDS:
            self.assertTrue(run(w,mode='direct')['terminal_peer_native_born'])
    def test_causal_first_contact_cut(self):
        index=next(i for i,e in enumerate(COUPLED_EDGES) if e==((3,0),(2,2)))
        for w in WORDS:
            r=run(w,cuts=(index,),strict=False)
            self.assertEqual(r['first_receiver_events'],[])
            self.assertEqual(r['third_input_events'],[])
    def test_third_input_bridge_cut(self):
        index=next(i for i,e in enumerate(COUPLED_EDGES) if e==((3,1),(9,0)))
        for w in WORDS:
            r=run(w,cuts=(index,),strict=False)
            self.assertEqual(r['third_input_events'],[])
    def test_source_cut_silences_world(self):
        for w in WORDS:
            self.assertEqual(run(w,cuts=(0,),strict=False)['native_rewrites'],0)
    def test_output_register_cut(self):
        index=next(i for i,e in enumerate(COUPLED_EDGES) if e==((11,1),(12,1)))
        for w in WORDS:
            self.assertEqual(run(w,cuts=(index,),strict=False)['terminal_observation'],{'status':'free'})
    def test_cut_panel(self):
        p=controls()
        self.assertEqual(set(p['outcomes']),{
            'source_silenced','first_carrier_disconnected','third_input_disconnected',
            'hub_disconnected','output_register_disconnected'})
    def test_identity_state_replay(self):
        for w in WORDS:
            r=run(w,trace=True)
            self.assertEqual(digest(r['final_state']),r['terminal_sha256'])
            self.assertEqual(len(r['events']),r['native_rewrites'])
    def test_first_versus_second_stage_event_order(self):
        for w in WORDS:
            r=run(w)
            self.assertGreater(r['third_input_events'][0]['event'],r['first_receiver_events'][0]['event'])
    def test_c_input_is_independently_relevant(self):
        for w in ('GD','DG','DD'):
            self.assertNotEqual(run(w+'G')['terminal_bit'],run(w+'D')['terminal_bit'])
    def test_a_and_b_relevance(self):
        self.assertNotEqual(run('GGG')['terminal_bit'],run('GDG')['terminal_bit'])
        self.assertNotEqual(run('GGG')['terminal_bit'],run('DGG')['terminal_bit'])
    def test_validate_states(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                r=run(w,mode=mode,trace=True)
                Universe.from_state(r['initial_state']).validate()
                Universe.from_state(r['final_state']).validate()
    def test_port_gating(self):
        for w in WORDS:
            r=run(w,mode='direct')
            self.assertTrue(r['first_receiver_events'][0]['born'])
            self.assertIn(r['terminal_bit'],'GD')
    def test_relabel_random_set(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                for seed in (0,1,7,23):
                    r=run(w,mode=mode,scheduler='random',seed=500+seed,relabel_seed=seed,strict=False)
                    self.assertEqual(r['terminal_bit'],
                        EXPECTED_CASCADE[w] if mode=='cascade' else EXPECTED_DIRECT[w])
    def test_max_scheduler(self):
        for w in WORDS:
            for mode in ('cascade','direct'):
                self.assertEqual(run(w,mode=mode,scheduler='max',strict=False)['terminal_bit'],
                    EXPECTED_CASCADE[w] if mode=='cascade' else EXPECTED_DIRECT[w])
    def test_invalid_bits(self):
        for b in ('','G','GG','XXX','GGGG'):
            with self.assertRaises(ValueError):initialize(b)
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):initialize('GGG',mode='x')
    def test_invalid_cut(self):
        with self.assertRaises(ValueError):initialize('GGG',cuts=(99,))
    def test_symbol_readout_converter(self):
        self.assertEqual(output_bit({'status':'linked','symbol':'gamma'}),'G')
        self.assertEqual(output_bit({'status':'linked','symbol':'delta'}),'D')
        self.assertEqual(output_bit({'status':'free'}),'?')
    def test_replay_serialization(self):
        for mode in ('cascade','direct'):
            for w in WORDS:
                r=run(w,mode=mode,trace=True)
                orig=Universe.from_state(r['initial_state'])
                for evt in r['events']:
                    self.assertEqual(digest(orig.state()),evt['before_sha256'])
                    self.assertEqual(orig.rewrite(*evt['pair']),evt['rule'])
                    self.assertEqual(digest(orig.state()),evt['after_sha256'])
                self.assertEqual(orig.state(),r['final_state'])
    def test_source_mutation_prohibited(self):
        u,r=initialize('GGG')
        before=copy.deepcopy(u.state())
        self.assertEqual(u.state(),before)
    def test_primary_initial_capacity(self):
        u,_=initialize('GGG')
        self.assertEqual(u.capacity,260)
        self.assertEqual(u.fuel,200)
    def test_constant_wiring_count_after_initialization(self):
        for w in WORDS:
            u,_=initialize(w)
            self.assertEqual(len(u.state()['wires']),13)


def _make_test(mode,word):
    def test(self):
        result=run(word,mode=mode,trace=True)
        expect=EXPECTED_CASCADE if mode=='cascade' else EXPECTED_DIRECT
        self.assertEqual(result['terminal_bit'],expect[word])
        self.assertEqual(result['initial_active_pairs'],[[1,2]])
        self.assertEqual(len(result['first_receiver_events']),1)
        self.assertTrue(result['first_receiver_events'][0]['born'])
        self.assertFalse(result['terminal_active_pairs'])
        if mode=='cascade':
            self.assertEqual(result['initial_observation'],INITIAL_OUTPUT)
            self.assertEqual(len(result['third_input_events']),1)
            self.assertTrue(result['third_input_events'][0]['born'])
        else:self.assertTrue(result['terminal_peer_native_born'])
    return test

for _mode in ('cascade','direct'):
    for _word in WORDS:
        setattr(G051Tests,f'test_individual_{_mode}_{_word}',_make_test(_mode,_word))

if __name__=='__main__':unittest.main()
