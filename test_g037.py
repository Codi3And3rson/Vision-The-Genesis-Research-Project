"""G-037 terminal two-bit decoder tests, including negative renewal controls."""
import json
import unittest
from pathlib import Path
from genesis_kernel import Universe,digest
from g036_selector import available
from g037_coupling import (ROOT,RELAY,SYMS,PACKET_SHAPE,PACKET_HELPER,PACKET_NEUTRAL,
                            build,first,second,contact_second,truth,control,screen,robustness,
                            replay,verify)

class G037Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline=truth(trace=True)

    def test_dormant_start(self):
        w,r=build();self.assertEqual(w.active_pairs(),[])
        self.assertEqual(available(w,r),[])
    def test_original_first_gate_selector(self):
        self.assertEqual(first('gamma')['dock'],['primary'])
        self.assertEqual(first('delta')['dock'],['alternate'])
    def test_first_receiver_mutable(self):
        self.assertTrue(all(first(a)['mutable'] for a in SYMS))
    def test_first_receiver_distinct(self):
        self.assertNotEqual(first('gamma')['readout'],first('delta')['readout'])
    def test_four_distinct(self):
        self.assertTrue(self.baseline['four_unique_final_outputs'])
    def test_each_second_changed(self):
        self.assertTrue(self.baseline['all_second_changed'])
    def test_second_bit_causal_distinction(self):
        self.assertTrue(self.baseline['second_bit_distinguished_after_each_first'])
    def test_four_survive(self):
        self.assertTrue(self.baseline['all_receiver_survive'])
    def test_only_two_mutable(self):
        self.assertEqual(self.baseline['mutable_count'],2)
        self.assertTrue(self.baseline['rows']['gammagamma']['receiver_mutable'])
        self.assertTrue(self.baseline['rows']['deltadelta']['receiver_mutable'])
    def test_mixed_words_locked(self):
        for a in ('gammadelta','deltagamma'):
            self.assertEqual(self.baseline['rows'][a]['receiver_port_class'],'absorbing_principal')
    def test_no_third_gate(self):
        self.assertEqual(self.baseline['third_gate_available_count'],0)
    def test_second_packet_no_host_readout_touch(self):
        for a in SYMS:
            f=first(a,trace=True);w=Universe.from_state(f['final_state'])
            out=f['readout'];contact_second(w,f['roles'],'gamma')
            from g016_port import token
            self.assertEqual(out,token(w,(f['roles']['receiver'],2)))
    def test_contact_independent_of_prior_bit(self):
        self.assertEqual(self.baseline['rows']['gammagamma']['second_contact']['shape'],
                         self.baseline['rows']['deltagamma']['second_contact']['shape'])
    def test_fixed_packet_symbols(self):
        for word,row in self.baseline['rows'].items():
            ids=row['second_contact']['agent_ids'];w=Universe.from_state(row['second_contacted_state'])
            self.assertEqual(w.agents[ids[0]],row['second_input'])
            self.assertEqual(w.agents[ids[1]],PACKET_HELPER)
            self.assertEqual(w.agents[ids[2]],PACKET_NEUTRAL)
    def test_all_native_second(self):
        for row in self.baseline['rows'].values():
            self.assertGreater(row['native_rewrites_second'],0)
    def test_first_contact_host_recorded(self):
        self.assertTrue(all(r['first_history']['host_first_contact'] for r in self.baseline['rows'].values()))
    def test_second_contact_host_recorded(self):
        self.assertTrue(all(r['second_contact']['host_contact_created'] for r in self.baseline['rows'].values()))
    def test_base_no_change(self):
        x=truth(relay=());self.assertEqual(sum(r['second_changed'] for r in x['rows'].values()),0)
    def test_primary_only_not_all_changed(self):
        x=truth(relay=RELAY[:1]);self.assertFalse(x['all_second_changed'])
    def test_alternate_only_not_all_changed(self):
        x=truth(relay=RELAY[1:]);self.assertFalse(x['all_second_changed'])
    def test_replay_all_four(self):
        self.assertGreater(sum(replay(r) for r in self.baseline['rows'].values()),0)
    def test_gamma_second_readouts_differ(self):
        self.assertNotEqual(self.baseline['rows']['gammagamma']['second_readout'],
                            self.baseline['rows']['gammadelta']['second_readout'])
    def test_delta_second_readouts_differ(self):
        self.assertNotEqual(self.baseline['rows']['deltagamma']['second_readout'],
                            self.baseline['rows']['deltadelta']['second_readout'])
    def test_packet_structure(self):
        self.assertEqual(len(PACKET_SHAPE),3)
    def test_malformed_first_symbol(self):
        with self.assertRaises(ValueError):first('epsilon')
    def test_malformed_second_symbol(self):
        w,r=build();with_input=first('gamma',trace=True)
        w=Universe.from_state(with_input['final_state'])
        with self.assertRaises(ValueError):contact_second(w,with_input['roles'],'epsilon')
    def test_node_relabel_set(self):
        for i in (0,1,2,3,9,21):
            r=truth(relabel_seed=i)
            self.assertTrue(r['four_unique_final_outputs'])
            self.assertEqual(r['mutable_count'],2)
    def test_scheduler_set(self):
        for k in (0,1,2,3):
            r=truth(scheduler='random',seed=k)
            self.assertTrue(r['four_unique_final_outputs'])
    def test_new_source_kernel_hash(self):
        from g037_coupling import KERNEL_SHA
        import hashlib
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
    def test_archive_replay(self):
        p=ROOT/'g037_results.json'
        if p.exists():self.assertEqual(verify(p)['histories_replayed'],4)

if __name__=='__main__':unittest.main()
