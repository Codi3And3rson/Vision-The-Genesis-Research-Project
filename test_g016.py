"""G-016 native port-token and strict repeated-delivery regression tests."""
import hashlib,json,sqlite3,shutil,tempfile,unittest
from pathlib import Path
from genesis_kernel import Universe,digest,ARITY
from genesis_bridge import BridgeWorld,seed_141,OUTPUT
from g016_port import (relay_base,relay_run,relay_experiment,token,
                       relay_label_checks,port_trial,port_round,pulse_port,
                       port_screen,port_label_checks,verify_report)
from g016_archive import prepare,verify

class GenesisG016Tests(unittest.TestCase):
    def test_original_native_laws_untouched(self):
        self.assertEqual(hashlib.sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),
                         '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
        self.assertEqual(ARITY,{'gamma':2,'delta':2,'epsilon':0})

    def test_receiver_port_observation_read_only(self):
        u=relay_base();before=u.state()
        for i in range(10):self.assertEqual(token(u,(5,1)),{'status':'linked','symbol':'gamma','peer_port':1})
        self.assertEqual(u.state(),before)

    def test_no_activity_without_input(self):
        out=relay_run(sham=True)
        self.assertEqual(out['native_steps'],0)
        self.assertTrue(out['source_survives'])

    def test_delta_and_epsilon_distinct_native_arrivals(self):
        for symbol in ('delta','epsilon'):
            o=relay_run(symbol,trace=True)
            self.assertEqual(o['receiver_token'],{'status':'linked','symbol':symbol,'peer_port':0})
            self.assertEqual(o['native_steps'],4)
            self.assertTrue(o['transmitted_resource_lineage'])
            self.assertTrue(o['receiver_survives'])
            changes=[e for e in o['events'] if e['kind']=='native_rewrite' and e['output_before']!=e['output_after']]
            self.assertEqual(len(changes),1)
            self.assertEqual(changes[0]['step'],4)
            self.assertTrue(changes[0]['input_derived'])
            self.assertEqual(len([e for e in o['events'] if e['kind']=='native_rewrite']),4)

    def test_gamma_indistinguishable_from_no_input_at_receiver(self):
        self.assertEqual(relay_run('gamma')['receiver_token'],relay_run(sham=True)['receiver_token'])
        self.assertEqual(relay_run('gamma')['native_steps'],1)
        # Gamma input causes native rewriting but is NOT a positive receiver output.
        self.assertFalse(relay_run('gamma')['transmitted_resource_lineage'])

    def test_source_is_consumed_not_reusable(self):
        for material in ('gamma','delta','epsilon'):
            out=relay_run(material,force_extra_input=True)
            self.assertFalse(out['source_survives'])
            self.assertFalse(out['second_input_accepted'])

    def test_all_four_links_necessary_for_epsilon_and_delta_delivery(self):
        for material in ('delta','epsilon'):
            expected=relay_run(material)['receiver_token']
            for cut in range(4):
                self.assertNotEqual(relay_run(material,cut=cut)['receiver_token'],expected)

    def test_simple_relay_does_not_add_agents_on_output_by_harness(self):
        result=relay_run('epsilon',trace=True)
        self.assertEqual(result['events'][0]['kind'],'external_input')
        self.assertTrue(all(e['kind']=='native_rewrite' for e in result['events'][1:]))
        self.assertTrue(all(e['rule']=='gamma-epsilon' for e in result['events'][1:]))

    def test_length_scaling_under_original_rules(self):
        for length in range(2,17):
            for symbol in ('delta','epsilon'):
                result=relay_run(symbol,hop_count=length,horizon=32)
                self.assertEqual(result['native_steps'],length)
                self.assertEqual(result['receiver_token'],{'status':'linked','symbol':symbol,'peer_port':0})
                self.assertTrue(result['receiver_survives'])

    def test_relay_experiment_acceptance(self):
        self.assertTrue(relay_experiment()['valid_one_use_channel'])

    def test_relay_label_invariance(self):
        result=relay_label_checks(32)
        self.assertEqual(result['passed'],96)

    def test_port_pulse_no_contact_no_input_derived(self):
        w=BridgeWorld.setup(seed_141(),3,3)
        p=pulse_port(w.state(),'epsilon',contact=False)
        self.assertEqual(p['derived_events'],0)

    def test_port_measurement_does_not_mutate_input_state(self):
        w=BridgeWorld.setup(seed_141(),3,3)
        before=json.dumps(w.state(),sort_keys=True)
        port_round(w.state())
        self.assertEqual(json.dumps(w.state(),sort_keys=True),before)

    def test_port_positive_is_finite(self):
        r=port_trial(3,3)
        self.assertEqual(r['passes'],[False,False,False,True])
        self.assertFalse(r['two_consecutive'])

    def test_port_label_invariance(self):
        self.assertEqual(port_label_checks(3,3,16)['passed'],16)

    def test_screen_counts_match_checked_reports(self):
        for f,expected in (('g016_calibration.json',8),('g016_holdout_a.json',8),('g016_holdout_b.json',6)):
            r=json.loads(Path(f).read_text())
            self.assertEqual(r['counts']['trials'],512)
            self.assertEqual(r['counts']['any_round'],expected)
            self.assertEqual(r['counts']['two_consecutive'],0)
            self.assertEqual(r['counts']['three_consecutive'],0)

    def test_small_subset_recomputed(self):
        r=port_screen(0,3,damages=(1,))
        saved=json.loads(Path('g016_calibration.json').read_text())
        expected=[x for x in saved['rows'] if x['damage']==1 and x['seed']<3]
        self.assertEqual(r['rows'],expected)

    def test_relay_archive_eight_worlds_verified(self):
        v=verify()
        self.assertEqual(v['worlds'],8)
        self.assertEqual(v['journal_entries'],27)

    def test_relay_archive_tamper_detected(self):
        with tempfile.TemporaryDirectory() as td:
            dst=Path(td)/'db.sqlite'
            shutil.copyfile('g016_relay.sqlite',dst)
            with sqlite3.connect(dst) as conn:
                conn.execute("UPDATE events SET event_hash='0' WHERE name='epsilon' AND seq=1")
            with self.assertRaises(AssertionError):verify(dst,'g016_relay_witness.json')

    def test_archive_prepared_input_is_native_initial_condition(self):
        u=prepare('epsilon')
        self.assertEqual(len(u.active_pairs()),1)
        self.assertEqual(u.tick,0)
        self.assertEqual(u.agents[6],'epsilon')

if __name__=='__main__':unittest.main()
