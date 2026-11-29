"""G-011 tests augment the 125 inherited test cases without modifying them."""
from __future__ import annotations
import json,tempfile,shutil,unittest
from pathlib import Path
from genesis_bridge import BridgeWorld,seed_141,OUTPUT,INPUT
from genesis_kernel import digest
from genesis_resilience import apply_intervention
from g011_reuse import output_observation,run_sequence,measure_pair
from g011_causal import one_pulse,evaluate,label_checks,archive_witness,verify_archive,screen
from g011_damage import damage_state,functional,check_one,screen as damage_screen
from g011_verify import verify,checked_json

class GenesisG011Tests(unittest.TestCase):
    def test_readout_is_not_destructive(self):
        u=seed_141();state=u.state()
        a=output_observation(u)
        b=output_observation(u)
        self.assertEqual(a,b)
        self.assertEqual(state,u.state())

    def test_readout_contains_only_local_symbols_and_port_data(self):
        o=output_observation(seed_141(),radius=2)
        self.assertEqual(set(o),{'present','free','shells'})
        self.assertTrue(o['present'])
        self.assertNotIn('node',json.dumps(o))

    def test_readout_reports_destroyed_anchor(self):
        bad=apply_intervention(seed_141(),{'kind':'remove_node','node':OUTPUT[0]})
        self.assertFalse(output_observation(bad)['present'])

    def test_readout_permutation_invariance(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        base=output_observation(w.u)
        for i in range(8):
            r,ids=w.relabel(i)
            self.assertEqual(base,output_observation(r.u,(ids[OUTPUT[0]],OUTPUT[1])))

    def test_coarse_screen_is_not_accepted_as_proof(self):
        c=measure_pair(3,95)
        self.assertTrue(c['valid'])
        self.assertEqual(c['a_rewrites'],[1,1,1])

    def test_two_round_witness_stays_one_unreset_world(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        state=w.state()
        outputs=[]
        for _ in range(3):
            v=one_pulse(state,'gamma')
            outputs.append(v['after']['present'])
            state=v['state']
        self.assertEqual(outputs,[True,True,True])
        self.assertNotEqual(state,w.state())

    def test_two_round_causality_then_no_third(self):
        r=evaluate(1,1)
        self.assertEqual([q['valid'] for q in r['rounds']],[True,True,False])
        self.assertTrue(r['consecutive_2'])
        self.assertFalse(r['repeat_3'])

    def test_resource_computes_near_output(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        a=one_pulse(w.state(),'gamma')
        b=one_pulse(w.state(),'delta')
        self.assertNotEqual(a['after'],b['after'])
        self.assertGreater(a['near_mixed'],0)
        self.assertGreater(b['near_mixed'],0)

    def test_probes_have_both_controls(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        state=w.state()
        a=one_pulse(state,'gamma')
        sham=one_pulse(state,'gamma',supply=False)
        isolated=one_pulse(state,'gamma',contact=False)
        self.assertNotEqual(a['after'],sham['after'])
        self.assertNotEqual(a['after'],isolated['after'])

    def test_damage_is_external_not_a_new_physics_rule(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        good=w.state();bad=damage_state(good,3)
        self.assertIsNotNone(bad)
        self.assertEqual(w.state(),good)
        self.assertEqual(len(bad['base']['agents']),len(good['base']['agents'])-1)

    def test_damage_rejects_anchors(self):
        w=BridgeWorld.setup(seed_141(),1,1)
        self.assertIsNone(damage_state(w.state(),INPUT[0]))
        self.assertIsNone(damage_state(w.state(),OUTPUT[0]))

    def test_no_strict_recovery_in_saved_damage_report(self):
        x=checked_json('damage_screen.json')
        self.assertEqual(x['counts']['qualified_recoveries'],0)
        self.assertEqual(x['counts']['injured_functional_trials'],66)

    def test_damage_counterexamples_have_missing_causal_support(self):
        x=checked_json('damage_screen.json')
        rows=[r for r in x['rows'] if r['restored']]
        self.assertEqual(len(rows),4)
        self.assertTrue(all(not r['qualified'] for r in rows))

    def test_archived_four_worlds_replay(self):
        records=json.loads(Path('reuse_witness.json').read_text())
        self.assertEqual(verify_archive('reuse_world.sqlite',records)['worlds'],4)

    def test_recorded_round_hashes_match_archive(self):
        records=json.loads(Path('reuse_witness.json').read_text())
        from genesis_bridge import BridgeArchive
        with BridgeArchive('reuse_world.sqlite') as a:
            for name,r in records.items():
                for p in r['rounds']:
                    sh=a.db.execute('SELECT state_hash FROM events WHERE name=? AND seq=?',
                      (name,p['event_seq'])).fetchone()
                    self.assertEqual(sh[0],p['state_hash'])

    def test_report_tampering_detected(self):
        x=checked_json('causal_near_screen.json')
        x['counts']['repeat_3']=100
        from genesis_kernel import digest
        self.assertNotEqual(x['checksum'],digest({k:v for k,v in x.items() if k!='checksum'}))

    def test_label_equivariance(self):
        self.assertEqual(label_checks(count=64)['passed'],64)

    def test_end_to_end_report_integrity(self):
        r=verify(recompute=False)
        self.assertEqual(r['tests_in_search'],2048)
        self.assertEqual(r['consecutive_two'],5)
        self.assertEqual(r['three_rounds'],0)

if __name__=='__main__':unittest.main()
