"""G-025 targeted regression tests; previous modules must remain unchanged."""
import unittest
from g024_renewal import generate,run,free_at_dock
from g024_verify import replay
from g025_interface import (first_round,packet_screen,packet_port_matchings,
                            four_bit_programming,mutation_search,archive,
                            mixed_symbol_mutation_search)
from g025_codec import pairings,codec_trial,screen
from genesis_kernel import Universe
from g016_port import token


class UniversalInputStudies(unittest.TestCase):
    def test_original_matched_gate(self):
        w,r,p,meta=generate(8)
        a=first_round(w,r,p,'gamma');b=first_round(w,r,p,'delta')
        self.assertTrue(a['ready']);self.assertFalse(b['ready'])
        self.assertTrue(b['changed']);self.assertFalse(b['mutable'])

    def test_symmetric_gate_swap(self):
        w,r,p,meta=generate(8);w.agents[meta['gates'][0]]='delta'
        self.assertFalse(first_round(w,r,p,'gamma')['ready'])
        self.assertTrue(first_round(w,r,p,'delta')['ready'])

    def test_same_world_not_mutated_by_alternatives(self):
        w,r,p,meta=generate(8);original=w.state();positions=dict(p)
        first_round(w,r,p,'gamma');first_round(w,r,p,'delta')
        self.assertEqual(w.state(),original);self.assertEqual(p,positions)

    def test_packets_have_no_binary_decoder(self):
        results=packet_screen()
        self.assertEqual(len(results['cases']),10)
        self.assertEqual(results['both_ready_count'],0)

    def test_pairing_enumerator_complete(self):
        self.assertEqual(len(packet_port_matchings()),26)
        self.assertEqual(len(pairings(8)),764)
        self.assertEqual(len(pairings(8)),len(set(pairings(8))))

    def test_four_bit_exhaustive(self):
        result=four_bit_programming()
        self.assertEqual(result['trials'],256)
        self.assertEqual(result['successes'],16)
        self.assertEqual(result['max_accepted_words_per_program'],1)
        self.assertEqual(result['all_programs_accept_all_words'],0)
        self.assertTrue(all(x['program']==x['word'] for x in result['winners']))

    def test_local_mutation_determinism(self):
        a=mutation_search(count=150,seed=2500000)
        b=mutation_search(count=150,seed=2500000)
        self.assertEqual(a,b)
        self.assertEqual(a['both_ready'],0)

    def test_mixed_mutation_determinism(self):
        a=mixed_symbol_mutation_search(count=100,seed=4500000)
        b=mixed_symbol_mutation_search(count=100,seed=4500000)
        self.assertEqual(a,b)

    def test_codec_can_process_both_without_decoding(self):
        w,r,p,meta=generate(8);w.agents[meta['gates'][0]]='delta'
        shape=((0,2),)
        a=codec_trial(w,r,p,'gamma',header='gamma',helper='gamma',shape=shape)
        b=codec_trial(w,r,p,'delta',header='gamma',helper='gamma',shape=shape)
        self.assertTrue(a['changed'] and b['changed'])
        self.assertTrue(a['receiver_mutable'] and b['receiver_mutable'])
        self.assertTrue(a['payload_native_participation'] and b['payload_native_participation'])
        self.assertEqual(a['readout_two_port'],b['readout_two_port'])
        self.assertNotEqual(a['rules'],b['rules'])

    def test_codec_screen_reduced(self):
        result=screen(max_shapes=50)
        self.assertEqual(result['native_readout_decoders'],0)
        self.assertEqual(result['two_port_decoders'],0)

    def test_witness_event_replay(self):
        evidence=archive()
        self.assertEqual(len(evidence['witnesses']),4)
        for w in evidence['witnesses']:
            self.assertTrue(replay(w['history'])['verified'])

    def test_no_input_no_rewrites(self):
        w,r,p,meta=generate(8)
        self.assertEqual(w.active_pairs(),[])
        self.assertEqual(len(free_at_dock(w,p)),1)

    def test_no_kernel_redefinition(self):
        import g025_interface,g025_codec
        self.assertIs(g025_interface.Universe,Universe)
        self.assertIs(g025_codec.Universe,Universe)


if __name__=='__main__':unittest.main()
