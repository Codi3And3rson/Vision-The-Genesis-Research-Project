"""G-041 reproducible controls, bounded exclusions, native gate-bank traces."""
import hashlib
import itertools
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe, digest
from g016_port import token
from g040_cascade import external_packet
from g041_gate_bank import (ROOT, KERNEL_SHA, seed, bank, run, enumeration,
                            connected_component, sham_control, scheduler_probe,
                            g040_costs, native_drain)
from g041_research import motif, evaluate, screen as motif_screen
from g041_renewal import screen as renewed_screen

class G041KernelAndBoundary(unittest.TestCase):
    def test_original_kernel_hash(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)

    def test_seed_is_exactly_five(self):
        u,r=seed()
        self.assertEqual(len(u.agents),5)
        self.assertEqual(len(u.wires)//2,4)
        self.assertFalse(u.active_pairs())

    def test_no_next_gate_prebuilt(self):
        u,r=seed()
        self.assertEqual(set(r),{'initial_gate','root','clock','anchor','stopper'})
        self.assertEqual({n for n in u.agents if (n,0) not in u.wires},{r['initial_gate'],r['root']})

    def test_original_physical_gate_consumed_when_contact_executes(self):
        u,r=seed()
        gate=r['initial_gate']
        external_packet(u,gate,'gamma')
        self.assertTrue(u.active_pairs())
        n,_=native_drain(u)
        self.assertGreater(n,0)
        self.assertNotIn(gate,u.agents)

    def test_first_both_inputs_manufacture_delta_gates(self):
        self.assertEqual(run(('gamma',))['pool_after_final'],2)
        self.assertEqual(run(('delta',))['pool_after_final'],1)

    def test_first_readouts_distinct(self):
        self.assertNotEqual(run(('gamma',))['root_observation'],run(('delta',))['root_observation'])

    def test_contacts_not_host_written_readout(self):
        r=run(('gamma',)*7)
        self.assertTrue(all(s['root_readout_unchanged_during_contact'] for s in r['stages']))

    def test_fixed_root_readout_immutable_after_first(self):
        for word in itertools.product(('gamma','delta'),repeat=4):
            r=run(word)
            if not r['complete']:continue
            first=r['stages'][0]['root_readout_after']
            self.assertTrue(all(s['root_readout_after']==first for s in r['stages']))

    def test_repeated_gates_natively_created(self):
        r=run(('gamma',)*12)
        self.assertTrue(r['complete'])
        for stage in r['stages'][1:]:
            self.assertEqual(stage['gate_provenance'],'native_created_in_prior_stage')
            self.assertNotEqual(stage['gate_id'],r['roles']['initial_gate'])

    def test_new_gate_is_in_root_component(self):
        for word in (('gamma',)*4,('delta','gamma','delta')):
            r=run(word,trace=True)
            self.assertTrue(r['complete'])
            u=Universe.from_state(r['final_state'])
            native_ids=set()
            for step in r['stages']:
                native_ids.update(step['native_new_agent_ids'])
            self.assertEqual(bank(u,r['roles']['root'],native_ids),r['stages'][-1]['pool_ids_after'])
            self.assertTrue(set(r['stages'][-1]['pool_ids_after']).issubset(connected_component(u,r['roles']['root'])))

    def test_native_created_ids_not_packet_ids(self):
        r=run(('gamma',)*5)
        all_packets=set(sum((s['packet_ids'] for s in r['stages']),[]))
        all_native=set(sum((s['native_new_agent_ids'] for s in r['stages']),[]))
        self.assertFalse(all_packets&all_native)
        self.assertTrue(all(s['gate_id'] in all_native for s in r['stages'][1:]))

    def test_delta_spends_one_stored_gate(self):
        a=run(('gamma','delta'))
        self.assertEqual([s['pool_after'] for s in a['stages']],[2,1])

    def test_gamma_adds_one_stored_gate(self):
        a=run(('gamma',)*6)
        self.assertEqual([s['pool_after'] for s in a['stages']],[2,3,4,5,6,7])

    def test_delta_delta_exhausts_bank(self):
        a=run(('delta','delta','gamma'))
        self.assertFalse(a['complete'])
        self.assertEqual(a['stalled_before_stage'],3)
        self.assertEqual(a['accepted_word'],'DD')

    def test_gamma_delta_delta_exhausts_bank(self):
        a=run(('gamma','delta','delta','gamma'))
        self.assertFalse(a['complete'])
        self.assertEqual(a['stalled_before_stage'],4)

    def test_two_messages_all_accepted_even_if_no_next_gate(self):
        for a,b in itertools.product(('gamma','delta'),repeat=2):
            self.assertTrue(run((a,b))['complete'])

    def test_100_gamma_messages_conditionally_possible(self):
        a=run(('gamma',)*100)
        self.assertTrue(a['complete'])
        self.assertTrue(a['gate_available_after_final'])
        self.assertEqual(a['pool_after_final'],101)
        self.assertEqual(a['total_native_rewrites'],301)
        self.assertEqual(a['terminal_agents'],499)

    def test_cap_and_fuel_finite(self):
        a=run(('gamma',)*100,capacity=512,fuel=512)
        self.assertTrue(a['complete'])
        with self.assertRaises(RuntimeError):
            run(('gamma',),capacity=5)
        with self.assertRaises(RuntimeError):
            run(('gamma',),fuel=1)

    def test_original_first_input_creates_no_auto_packet(self):
        r=run(('gamma',))
        self.assertTrue(r['stages'][0]['host_packet_manufactured'])
        self.assertTrue(r['packet_creation_and_all_gate_selection_remain_host_actions'])

    def test_empty_or_invalid_words_rejected(self):
        with self.assertRaises(ValueError):run([])
        with self.assertRaises(ValueError):run(('epsilon',))

class G041Experiment(unittest.TestCase):
    def test_full_length_counts(self):
        t=enumeration(8)['depths']
        expected=(2,4,6,10,18,32,60,110)
        self.assertEqual(tuple(t[str(i)]['completed'] for i in range(1,9)),expected)

    def test_root_readout_only_two_signatures_even_after_eight(self):
        t=enumeration(8)['depths']
        self.assertEqual(t['8']['distinct_root_port_readouts'],2)

    def test_28_schedule_conditions(self):
        a=scheduler_probe()
        self.assertTrue(a['all_completed'])
        self.assertEqual(a['conditions'],28)

    def test_sham_no_rewrite(self):
        a=sham_control('GG')
        self.assertEqual(a['native_rewrites'],0)
        self.assertTrue(a['gate_still_available'])
        self.assertTrue(a['root_readout_unchanged'])

    def test_g040_prebuilt_costs_linear(self):
        t=g040_costs()
        for d in range(3,10):
            self.assertEqual(t[str(d)]['prebuilt_agents'],5*d+9)
            self.assertEqual(t[str(d)]['prebuilt_wires'],5*d+13)

    def test_forty_native_events_replay(self):
        r=run(('gamma',)*40,trace=True)
        self.assertEqual(r['total_native_rewrites'],121)
        for stage in r['stages']:
            u=Universe.from_state(stage['contacted_state'])
            for e in stage['native_events']:
                self.assertEqual(u.rewrite(*e['pair']),e['rule'])
                self.assertEqual(digest(u.state()),e['after_hash'])
            self.assertEqual(u.state(),stage['native_final_state'])

    def test_two_bit_bounded_failure_readout(self):
        a=run(('gamma','gamma'))
        b=run(('gamma','delta'))
        self.assertEqual(a['root_observation'],b['root_observation'])
        self.assertNotEqual(a['pool_after_final'],b['pool_after_final'])

    def test_motif_replay_exists(self):
        a=evaluate('delta',(),())
        self.assertEqual(set(a['branches']),{'gamma','delta'})

    def test_motif_full_family_no_rearmed_root_pointer(self):
        out=motif_screen(max_helpers=2)
        self.assertEqual(out['counts']['enumerated'],21272)
        self.assertEqual(out['counts']['precontact_active_skipped'],1856)
        self.assertEqual(out['counts']['both_quiescent_root_survives'],19416)
        self.assertEqual(out['counts']['0_of_2_pointer_after_contact'],19416)
        self.assertFalse(out['witnesses_native_two_branch'])

    def test_router_screen_no_two_step_binary_renewal(self):
        out=renewed_screen(max_helpers=2,depth=3)
        self.assertEqual(out['counts']['enumerated'],3108)
        self.assertEqual(out['counts']['premature_skipped'],304)
        self.assertEqual(out['max_complete_depth'],1)
        self.assertFalse(out['target_examples'])

if __name__=='__main__':unittest.main()
