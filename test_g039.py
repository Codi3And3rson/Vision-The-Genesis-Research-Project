"""G-039 exact, causal, bounded-search and host-provenance regressions."""
from __future__ import annotations
import hashlib
import itertools
import json
import unittest
from pathlib import Path

from genesis_kernel import Universe, digest
from g016_port import token
from g037_coupling import SYMS, second as original_second
from g039_diversion import (ROOT, KERNEL_SHA, built_world, contacts_and_rewrites,
    truth, experiment, controls, release_sweep, packet_sweep, robustness,
    replay_stage)


class G039(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release=json.loads((ROOT/'g039_results.json').read_text())
        cls.truth=truth(trace=True)

    def test_kernel_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT/'genesis_kernel.py').read_bytes()).hexdigest(),KERNEL_SHA)
        self.assertEqual(self.release['kernel_sha256'],KERNEL_SHA)

    def test_original_120_module_hashes_preserved(self):
        old=json.loads((ROOT/'SOURCE_INTEGRITY_0_37.json').read_text())
        self.assertEqual(old['count'],120)
        for name,sha in old['python_files'].items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),sha)

    def test_dormant_prebuilt_bridge(self):
        u,r=built_world()
        self.assertEqual(u.wires[(r['third'],0)],(r['head'],1))
        self.assertEqual(u.wires[(r['third'],1)],(r['anchor'],0))
        self.assertFalse(u.active_pairs())

    def test_predeclared_interface(self):
        self.assertEqual(self.truth['rows']['gammagammagamma']['history']['roles']['third'],19)
        self.assertEqual(len({x['history']['roles']['third'] for x in self.truth['rows'].values()}),1)

    def test_first_native_release_both_bits(self):
        self.assertTrue(self.truth['all_first_stage_release'])
        self.assertTrue(self.truth['all_second_stage_third_gate_available'])
        for a in SYMS:
            u,r,h=contacts_and_rewrites(a,'gamma')
            self.assertTrue(h['first']['third_gate_free'])
            self.assertTrue(h['second']['third_gate_free'])

    def test_four_original_second_readouts_unchanged(self):
        for a,b in itertools.product(SYMS,repeat=2):
            u,r,h=contacts_and_rewrites(a,b)
            self.assertEqual(h['second']['observation']['port2'],original_second(a,b)['second_readout'])

    def test_second_all_changed_port2(self):
        self.assertTrue(self.truth['all_second_native_port2_changes'])

    def test_second_four_distinct_readouts(self):
        self.assertTrue(self.truth['four_second_distinct'])

    def test_all_eight_codes_distinct(self):
        self.assertTrue(self.truth['eight_distinct_terminal_codes'])

    def test_all_eight_third_events_causal(self):
        self.assertTrue(self.truth['all_third_native_port1_changes'])
        self.assertEqual({e['third']['native_rewrites'] for e in self.truth['rows'].values()}, {3})

    def test_third_preserves_original_port2(self):
        self.assertTrue(self.truth['all_third_port2_unchanged'])

    def test_all_terminal(self):
        self.assertTrue(self.truth['all_survive_quiescent'])

    def test_not_all_mutable(self):
        self.assertEqual(self.truth['mutable_first_port_after_third'],4)
        self.assertEqual(self.truth['principal_locks_second_port'],4)
        for word,row in self.truth['rows'].items():
            self.assertEqual(row['third']['port1_class'],
                             'absorbing_principal' if word.endswith('gamma') else 'mutable_auxiliary')

    def test_locked_old_ports_unchanged_in_mixed_words(self):
        for word in ('gammadelta','deltagamma'):
            self.assertEqual(self.truth['rows'][word+'gamma']['third']['port2_class'],'absorbing_principal')
            self.assertEqual(self.truth['rows'][word+'delta']['third']['port2_class'],'absorbing_principal')

    def test_fixed_third_packet_one_helper(self):
        self.assertEqual(self.truth['rows']['gammagammagamma']['third']['native_rewrites'],3)
        row=self.truth['rows']['gammagammagamma']
        pre=row['third']['states']['before_manufacture'];contact=row['third']['states']['contacted']
        old_agents=len(pre['agents']); self.assertEqual(len(contact['agents']),old_agents+2)
        p=contact['next_id']-2;helper=p+1
        u=Universe.from_state(contact)
        self.assertEqual(u.wires[(p,2)],(helper,0))
        self.assertEqual(u.wires[(p,0)],(row['history']['roles']['third'],0))

    def test_all_native_events_replay_and_hash(self):
        for word,row in self.truth['rows'].items():
            h=row['history']; s=h['states'];ev=h['native_events']; third=row['third']
            for name,contacted,events,final in [
                ('first',s['first_contacted'],ev['first'],s['first_final']),
                ('second',s['second_contacted'],ev['second'],s['second_final']),
                ('third',third['states']['contacted'],third['native_events'],third['states']['final'])]:
                with self.subTest(word=word,stage=name):
                    self.assertTrue(replay_stage(contacted,events,final))
            self.assertEqual(third['final_hash'],digest(third['states']['final']))

    def test_no_initial_host_written_readout(self):
        for row in self.truth['rows'].values():
            h=row['history'];s=h['states']
            self.assertEqual(set(tuple(map(tuple,w)) for w in s['first_prepared']['wires']) |
                             {tuple(sorted((tuple([h['roles']['head'],0]),tuple([h['roles']['input_carrier'],0]))))},
                             set(tuple(map(tuple,w)) for w in s['first_contacted']['wires']))
            self.assertEqual(row['third']['before'],row['history']['second']['observation'])

    def test_sham_counterfactual(self):
        x=self.release['controls']['sham']
        self.assertEqual(x['tested'],8)
        self.assertEqual(x['receiver_unchanged'],8)
        self.assertEqual(x['native_rewrites'],0)

    def test_decoy_counterfactual(self):
        x=self.release['controls']['decoy']
        self.assertEqual(x['tested'],8)
        self.assertEqual(x['receiver_unchanged'],8)
        self.assertGreater(x['native_rewrites'],0)

    def test_static_blocker_counterfactual(self):
        self.assertTrue(self.release['controls']['static_blocker']['third_gate_stays_protected'])

    def test_controls_recompute(self):
        self.assertEqual(controls(),self.release['controls'])

    def test_release_sweep_full_count(self):
        s=self.release['prelock_bridge_sweep']['counts']
        self.assertEqual(s['attempted'],196)
        self.assertEqual(s['valid_first'],100)
        self.assertEqual(s['valid_second'],80)
        self.assertEqual(s['released_all_four_after_second'],32)
        self.assertEqual(s['also_released_both_after_first'],32)
        self.assertEqual(s['released_and_four_distinct'],32)

    def test_release_sweep_recompute(self):
        self.assertEqual(release_sweep(),self.release['prelock_bridge_sweep'])

    def test_third_packet_two_agent_family(self):
        a=self.release['third_packet_sweep']['panels'][0]['counts']
        self.assertEqual(a['attempted'],52)
        self.assertEqual(a['valid_eight'],48)
        self.assertEqual(a['eight_unique_all_causal'],3)
        self.assertEqual(a['max_mutable_all_causal'],4)

    def test_third_packet_three_agent_family(self):
        a=self.release['third_packet_sweep']['panels'][1]['counts']
        self.assertEqual(a['attempted'],2752)
        self.assertEqual(a['valid_eight'],2408)
        self.assertEqual(a['eight_unique_all_causal'],216)
        self.assertEqual(a['max_mutable_all_causal'],4)

    def test_third_packet_sweep_recompute(self):
        self.assertEqual(packet_sweep(),self.release['third_packet_sweep'])

    def test_robustness_saved(self):
        self.assertEqual(self.release['schedule_and_relabel_robustness']['counts'],{'paired_conditions':58,'passed':58})
        self.assertEqual(self.release['schedule_and_relabel_robustness']['issues'],[])

    def test_robustness_recompute(self):
        self.assertEqual(robustness(),self.release['schedule_and_relabel_robustness'])

    def test_source_saved_witness_recomputed(self):
        self.assertEqual(self.truth,self.release['witness'])

    def test_provenance_no_autonomous_claim(self):
        self.assertTrue(all(self.release['host_provenance'][k] for k in ('initial_circuit','bridge',
                        'first_input_assignment','first_contact','second_packet_build_and_contact',
                        'third_packet_build_and_contact')))
        self.assertTrue(self.release['limits']['no_autonomous_input_manufacture'])
        self.assertTrue(self.release['limits']['all_terminal_not_renewable'])

if __name__=='__main__': unittest.main()
