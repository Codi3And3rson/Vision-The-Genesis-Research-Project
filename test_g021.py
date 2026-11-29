"""G-021 regression tests: native cascading, external contacts and limits."""
import copy
import unittest
from genesis_kernel import Universe
from g019_invariants import port_class
from g016_port import token
from g021_cascades import (make_ladder, run_ladder, relabel_ladder, replay,
                           make_archive, experiment, wire_cut_control,
                           isolated_input_control, terminal_input_control)


class CascadeTests(unittest.TestCase):
    def test_reject_bad_stage_count(self):
        for n in (-1, 0):
            with self.assertRaises(ValueError):make_ladder(n)

    def test_reject_invalid_mode(self):
        with self.assertRaises(ValueError):make_ladder(7, 'magic_repair')

    def test_reject_bad_starting_symbol(self):
        with self.assertRaises(ValueError):make_ladder(7, first_symbol='epsilon')

    def test_native_one_initial_pair(self):
        for n in (1,2,7,12,32):
            w, receiver, pairs, terminal = make_ladder(n, 'native')
            self.assertEqual(w.active_pairs(),[pairs[0]])
            self.assertEqual(len(w.agents),2*n+2)

    def test_contact_dormant(self):
        for n in (1,2,7,12,32):
            w,r,p,t = make_ladder(n,'contact')
            self.assertEqual(w.active_pairs(),[])
            self.assertEqual(port_class(w,r,1),'mutable_auxiliary')

    def test_native_lengths(self):
        for n in (1,2,7,12,32):
            for first in ('gamma','delta'):
                result = run_ladder(n,'native',first)
                self.assertEqual(result['observable_changes'],n)
                self.assertEqual(result['native_rewrites'],n)
                self.assertEqual(result['external_contacts'],0)
                self.assertEqual(result['final_agents'],2)
                self.assertTrue(result['receiver_survives'])
                self.assertTrue(result['remaining_mutable'])

    def test_gated_lengths(self):
        for n in (1,2,7,12,32):
            for first in ('gamma','delta'):
                result = run_ladder(n,'contact',first)
                self.assertEqual(result['observable_changes'],n)
                self.assertEqual(result['external_contacts'],n)
                self.assertEqual(result['native_rewrites'],n)
                self.assertEqual(result['final_agents'],2)
                self.assertTrue(result['remaining_mutable'])

    def test_native_and_contact_same_endpoint(self):
        for n in (1,2,7,12):
            for first in ('gamma','delta'):
                a=run_ladder(n,'native',first)
                b=run_ladder(n,'contact',first)
                self.assertEqual(a['final_hash'],b['final_hash'])
                self.assertEqual(a['final_token'],b['final_token'])

    def test_all_stages_alternate(self):
        for mode in ('native','contact'):
            r=run_ladder(12,mode)
            symbols=[r['records'][0]['before']['symbol']] + [x['after']['symbol'] for x in r['records']]
            self.assertEqual(symbols,['gamma' if i%2==0 else 'delta' for i in range(13)])
            self.assertTrue(all(row['before_class']=='mutable_auxiliary' and row['after_class']=='mutable_auxiliary' for row in r['records']))

    def test_any_sender_selection_single_active_pair(self):
        for mode in ('native','contact'):
            base=run_ladder(12,mode)
            for scheduler in ('min','max','random'):
                candidate=run_ladder(12,mode,scheduler=scheduler,scheduler_seed=31)
                self.assertEqual([x['after'] for x in candidate['records']], [x['after'] for x in base['records']])

    def test_renaming(self):
        base=run_ladder(7,'native')
        for seed in range(16):
            r=run_ladder(7,'native',relabel_seed=seed)
            self.assertEqual([(x['rule'],x['after']) for x in r['records']], [(x['rule'],x['after']) for x in base['records']])

    def test_relabel_uses_valid_port_graph(self):
        world,r,p,t=make_ladder(7,'native')
        v,rr,pp,tt = relabel_ladder(world,r,p,t,99)
        v.validate()
        self.assertEqual(len(v.agents),len(world.agents))
        self.assertEqual(len(v.wires),len(world.wires))
        self.assertEqual(token(v,(rr,1)),token(world,(r,1)))

    def test_unconnected_contact_control(self):
        w,r,p,t=make_ladder(7,'contact')
        self.assertEqual(w.active_pairs(),[])
        self.assertIsNone(w.step())

    def test_broken_native_gate(self):
        row=wire_cut_control(7,2)
        self.assertEqual(row['native_rewrites'],2)
        self.assertEqual(row['observable_changes'],2)
        self.assertGreater(row['remaining_agents'],2)

    def test_bad_cut(self):
        with self.assertRaises(ValueError): wire_cut_control(7,7)

    def test_isolated_inputs_do_not_implement_contact(self):
        for symbol in ('gamma','delta','epsilon'):
            row=isolated_input_control(7,symbol)
            self.assertEqual(row['native_rewrites'],1)
            self.assertNotEqual(row['port_class'],'mutable_auxiliary')
            self.assertTrue(row['receiver_survives'])

    def test_terminal_isolated_inputs_absorb(self):
        for symbol in ('gamma','delta','epsilon'):
            row=terminal_input_control(7,symbol)
            self.assertNotEqual(row['port_class'],'mutable_auxiliary')
            self.assertEqual(row['native_rewrites'],1)

    def test_terminal_node_preserves_native_symbol(self):
        for n in (7,8):
            w,rec,pairs,t=make_ladder(n)
            self.assertNotEqual(w.agents[pairs[-1][0]],w.agents[t])

    def test_incremental_no_partial_reinitialization(self):
        for mode in ('native','contact'):
            partial=run_ladder(7,mode,stop_after=3)
            self.assertEqual(partial['observable_changes'],3)
            self.assertEqual(partial['final_agents'],10)

    def test_world_state_distinct(self):
        w,rec,p,t=make_ladder(7,'native')
        before=w.state()
        _=run_ladder(7,'native')
        self.assertEqual(w.state(),before)

    def test_valid_replay(self):
        for history in make_archive()['histories']:
            proof=replay(history)
            self.assertTrue(proof['verified'])

    def test_replay_tampered_hash_rejected(self):
        trace=run_ladder(7,'contact',with_history=True)
        trace['events'][0]['state_hash']='0'*64
        with self.assertRaises(AssertionError):replay(trace)

    def test_replay_tampered_contact_rejected(self):
        trace=run_ladder(7,'contact',with_history=True)
        trace['events'][0]['pair'][0]=trace['receiver']
        with self.assertRaises((AssertionError,ValueError)):replay(trace)

    def test_replay_tampered_rule_rejected(self):
        trace=run_ladder(7,'native',with_history=True)
        trace['events'][0]['rule']='gamma-delta'
        with self.assertRaises(AssertionError):replay(trace)

    def test_every_event_hash_chains(self):
        for history in make_archive()['histories']:
            for a,b in zip(history['events'],history['events'][1:]):
                self.assertEqual(a['event_hash'],b['previous_event_hash'])

    def test_report_relabels_and_schedules(self):
        result=experiment()
        self.assertEqual(sum(x['tested'] for x in result['relabels']),256)
        self.assertEqual(sum(x['passed'] for x in result['relabels']),256)
        self.assertEqual(result['scheduler_trials'],{'total':48,'passed':48})

    def test_no_spontaneous_same_thing_as_contact(self):
        gated=run_ladder(7,'contact')
        native=run_ladder(7,'native')
        self.assertEqual(gated['initial_active_pairs'],0)
        self.assertEqual(native['initial_active_pairs'],1)
        self.assertEqual(gated['external_contacts'],7)
        self.assertEqual(native['external_contacts'],0)


if __name__=='__main__':unittest.main()
