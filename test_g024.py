"""Regression tests for fixed spatial contact and native cap renewal."""
import unittest
from genesis_kernel import Universe
from g016_port import token
from g019_invariants import port_class
from g022_packets import gate_symbols
from g024_renewal import (generate,free_at_dock,attach_at_dock,native_drain,run,
    scale,search_words,test_relabels,test_schedulers,ablations,fixed_node_theorem)
from g024_verify import replay,verify_archive,verify_source

class G024Tests(unittest.TestCase):
    def test_initial_quiescent(self):
        w,r,pos,_=generate();self.assertEqual(w.active_pairs(),[])

    def test_only_one_input_port_at_dock(self):
        w,r,pos,meta=generate();self.assertEqual(free_at_dock(w,pos),meta['gates'][:1])

    def test_remaining_gates_blocked(self):
        w,r,pos,meta=generate()
        self.assertTrue(all((n,0) in w.wires for n in meta['gates'][1:]))

    def test_no_prearmed_cap_pairs(self):
        w,r,pos,meta=generate()
        self.assertEqual(w.active_pairs(),[])
        self.assertEqual(len(meta['caps']),7)

    def test_packet_does_not_write_receiver_directly(self):
        w,r,pos,_=generate()
        before=token(w,(r,1));packet,choices=attach_at_dock(w,pos,'gamma')
        self.assertIsNotNone(packet);self.assertEqual(before,token(w,(r,1)))

    def test_one_round_three_lawful_rewrites(self):
        w,r,pos,_=generate();packet,choices=attach_at_dock(w,pos,'gamma')
        self.assertEqual(native_drain(w,pos),['gamma-gamma']*3)
        self.assertEqual(len(free_at_dock(w,pos)),1)

    def test_protected_next_gate_is_unlocked(self):
        w,r,pos,meta=generate();attach_at_dock(w,pos,'gamma');native_drain(w,pos)
        self.assertEqual(free_at_dock(w,pos),[meta['gates'][1]])

    def test_first_gate_consumed(self):
        w,r,pos,meta=generate();first=meta['gates'][0];attach_at_dock(w,pos,'gamma');native_drain(w,pos)
        self.assertNotIn(first,w.agents)

    def test_receiver_stays_identical(self):
        w,r,pos,meta=generate()
        for sym in meta['types']:
            attach_at_dock(w,pos,sym);native_drain(w,pos)
            self.assertIn(r,w.agents)
            self.assertEqual(port_class(w,r,1),'mutable_auxiliary')

    def test_dock_unchanged_after_seven_rounds(self):
        r=run(gate_symbols(8)[:7]);self.assertEqual(r['dock_contact_cell'],[0,0]);self.assertEqual(r['future_contact_slots'],1)

    def test_seven_distinguishable_responses(self):
        r=run(gate_symbols(8)[:7]);self.assertEqual(r['changed_rounds'],7)
        self.assertTrue(all(x['changed'] for x in r['rows']))

    def test_eight_messages(self):
        r=run(gate_symbols(8));self.assertEqual((r['changed_rounds'],r['native_rewrites']),(8,23))
        self.assertEqual(r['future_contact_slots'],0)

    def test_long_circuit(self):
        n=96;word=gate_symbols(n)
        r=run(word,stages=n);self.assertEqual(r['native_rewrites'],3*n-1)
        self.assertTrue(r['all_processed'] and r['receiver_mutable'])

    def test_mismatch_absorbs_receiver(self):
        r=run(['delta','gamma']);self.assertEqual(r['processed'],1)
        self.assertFalse(r['receiver_mutable'])

    def test_wrong_packet_does_not_move_to_matching_gate(self):
        w,r,pos,meta=generate()
        packet,choice=attach_at_dock(w,pos,'delta')
        self.assertEqual(choice,meta['gates'][:1]);self.assertNotEqual(w.agents[choice[0]],'delta')

    def test_zero_input_is_quiescent(self):
        r=run([]);self.assertEqual(r['processed'],0);self.assertEqual(r['native_rewrites'],0)

    def test_invalid_input(self):
        for seq in (['epsilon'],['gamma']*9):
            with self.assertRaises(ValueError):run(seq)

    def test_all_scale_constructions(self):
        self.assertTrue(all(x['completed'] and x['responses']==x['stages'] and x['receiver_mutable']
            and x['all_intermediate_slots_unique'] for x in scale()))

    def test_exhaustive_arbitrary_words_negative(self):
        x=search_words();self.assertEqual((x['attempts'],x['successes']),(512,4))

    def test_only_preencoded_words_succeed(self):
        x=search_words()
        self.assertEqual(len(x['successful_words']),4)
        for row in x['successful_words']:
            self.assertEqual(row['word'],''.join(s[0] for s in gate_symbols(7,row['pattern'],row['first'])))

    def test_relabel_invariance(self):
        self.assertEqual(sum(x['passed'] for x in test_relabels()),256)

    def test_scheduler_invariance(self):
        x=test_schedulers();self.assertEqual((x['trials'],x['passed']),(48,48))

    def test_protective_cap_cuts_block_release(self):
        x=ablations();self.assertFalse(x[0]['next_gate_exposed']);self.assertFalse(x[1]['next_gate_exposed'])

    def test_cap_gate_edge_cut_causes_ambiguous_dock(self):
        x=ablations()[2];self.assertEqual(x['dock_free_ports'],2)

    def test_fixed_agent_not_reusable(self):
        self.assertTrue(fixed_node_theorem()['both_consumed'])

    def test_event_replay(self):
        r=run(gate_symbols(8)[:7],history=True);self.assertTrue(replay(r)['verified'])

    def test_mismatch_event_replay(self):
        r=run(['delta','gamma'],history=True);self.assertTrue(replay(r)['verified'])

    def test_archived_event_replay(self):
        self.assertEqual(len(verify_archive()),4)

    def test_founding_laws_unchanged(self):
        self.assertEqual(verify_source()['inherited_python_modules_unchanged'],76)

if __name__=='__main__':unittest.main()
