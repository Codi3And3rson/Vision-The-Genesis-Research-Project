"""G-023: strict tests of external receiver-relative socket resolution."""
import unittest

from genesis_kernel import Universe
from g016_port import token
from g019_invariants import port_class
from g022_packets import build, inject, drain, gate_symbols
from g023_interface import (resolve_socket,run,run_controls,exhaustive_words,
    fixed_physical_socket_control,relabel_controls,scheduler_controls,matched_sequence)
from g023_verify import replay_one


class InterfaceTests(unittest.TestCase):
    def test_first_socket_is_native_neighbor(self):
        w,r,p,t,gates,types=build(8)
        self.assertEqual(resolve_socket(w,r),(gates[0],types[0]))

    def test_socket_moves_with_receiver_while_receiver_survives(self):
        w,r,p,t,gates,types=build(8)
        for i in range(8):
            self.assertEqual(resolve_socket(w,r),(gates[i],types[i]))
            inject(w,resolve_socket(w,r)[0],types[i]);self.assertEqual(len(drain(w)),2)
            self.assertIn(r,w.agents)
        self.assertIsNone(resolve_socket(w,r))

    def test_seven_matched_messages(self):
        out=run(matched_sequence(8,'alternating','gamma')[:7])
        self.assertEqual(out['successful_responses'],7)
        self.assertEqual(out['rewrites'],14)
        self.assertTrue(out['same_receiver'] and out['future_socket'])
        self.assertTrue(all(r['matched'] for r in out['rows']))

    def test_uniform_delta_word(self):
        out=run(['delta']*7,pattern='uniform',first_symbol='delta')
        self.assertTrue(out['seven_continuous'] and out['future_socket'])

    def test_wrong_first_symbol_locks_receiver(self):
        out=run(['delta','gamma'],stages=8)
        self.assertEqual(out['processed'],1)
        self.assertFalse(out['future_socket'])
        self.assertEqual(out['stopped'],'receiver_absorbed_or_lost')
        self.assertFalse(out['rows'][0]['receiver_mutable'])

    def test_extra_packet_is_not_accepted_after_wrong_word(self):
        out=run(['delta','gamma'])
        self.assertEqual(out['external_packets'],1)

    def test_exhaustive_binary_word_failure(self):
        result=exhaustive_words()
        self.assertEqual(result['attempts'],512)
        self.assertEqual(result['success_count'],4)
        self.assertEqual(result['halt_reasons']['receiver_absorbed_or_lost'],508)

    def test_each_success_is_preencoded_word(self):
        result=exhaustive_words()
        for x in result['successful_words']:
            self.assertEqual(x['word'],matched_sequence(7,x['pattern'],x['first']))

    def test_baseline_equivalence(self):
        self.assertEqual(len(run_controls()),16)

    def test_label_invariance(self):
        self.assertEqual(sum(x['passed'] for x in relabel_controls()),256)

    def test_scheduler_invariance(self):
        result=scheduler_controls()
        self.assertEqual((result['trials'],result['passed']),(96,96))

    def test_physical_gate_consumed(self):
        self.assertTrue(all(not x['same_physical_socket_survives'] for x in fixed_physical_socket_control()))

    def test_free_receiver_aux_becomes_absorbing_after_principal_packet(self):
        w,r,_,_,_,_=build(8)
        # r.aux2 is free in the baseline.
        self.assertNotIn((r,2),w.wires)
        p=w.new_agent('gamma');w.connect((p,1),(p,2));w.connect((p,0),(r,2))
        self.assertEqual(w.active_pairs(),[])
        self.assertEqual(port_class(w,r,2),'absorbing_principal')
        with self.assertRaises(ValueError):w.connect((r,2),(w.new_agent('gamma'),0))

    def test_zero_input_quiescence(self):
        w,_,_,_,_,_=build(8)
        self.assertEqual(w.active_pairs(),[])

    def test_cut_receiver_edge_prevents_resolution(self):
        w,r,*_=build(8)
        near=w.wires.pop((r,1));w.wires.pop(near)
        self.assertIsNone(resolve_socket(w,r))
        w.validate()

    def test_cut_stage_to_gate_prevents_resolution(self):
        w,r,*_=build(8)
        near=w.wires[(r,1)];a=near[0]
        gate_edge=w.wires.pop((a,0));w.wires.pop(gate_edge)
        self.assertIsNone(resolve_socket(w,r));w.validate()

    def test_missing_receiver_prevents_resolution(self):
        w,r,*_=build(8)
        self.assertIsNone(resolve_socket(w,10_000))

    def test_invalid_words(self):
        for word in ([],['epsilon'],['gamma']*9):
            with self.assertRaises(ValueError):run(word)

    def test_two_worlds_do_not_share_state(self):
        a=run(['gamma','delta']);b=run(['gamma','delta'])
        self.assertEqual(a['final_hash'],b['final_hash'])
        self.assertEqual(a['rewrites'],b['rewrites'])

    def test_archive_replay_matched(self):
        from g023_interface import run
        out=run(['gamma','delta','gamma'],history=True)
        self.assertTrue(replay_one(out)['verified'])

    def test_archive_replay_mismatched(self):
        out=run(['delta','gamma'],history=True)
        self.assertEqual(replay_one(out)['rounds'],1)

    def test_packet_attachment_does_not_touch_receiver(self):
        w,r,p,t,gates,types=build(8)
        old=token(w,(r,1));inject(w,resolve_socket(w,r)[0],'gamma')
        self.assertEqual(old,token(w,(r,1)))

if __name__=='__main__':unittest.main()
