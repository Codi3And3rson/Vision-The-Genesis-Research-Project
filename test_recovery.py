"""G-005 verification tests: no new universe rules, fail-closed artifacts."""
import json
import tempfile
import unittest
from pathlib import Path

from genesis_functional import available_ports
from genesis_kernel import ARITY, Universe, UniverseArchive, digest
from genesis_recovery import (INP, OUT, CRITICAL_NODE, archive_witnesses,
                              components, connected, connectivity_theorem_check,
                              grow_reservoir, is_original_function, load_source,
                              no_reservoir_control, paired_trial, produce_report,
                              verify_report, verify_witnesses)
from genesis_resilience import apply_intervention
from genesis_explorer import random_net

SOURCE = Path(__file__).with_name('functional_report.json')

class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base,cls.g004=load_source(SOURCE)

    def test_original_critical_node_loss_disables_measured_function(self):
        control=no_reservoir_control(self.base)
        self.assertTrue(control['loss_verified'])
        self.assertTrue(control['connected_before'])
        self.assertFalse(control['connected_after'])

    def test_critical_loss_severs_input_from_output(self):
        damaged=apply_intervention(self.base,{'kind':'remove_node','node':3})
        self.assertEqual(sorted(components(damaged)),[[1,7],[2,5,6,8],[4]])

    def test_one_sided_reservoir_cannot_reconnect(self):
        root, meta=grow_reservoir(self.base,seed=0,two_sided=False)
        injured=apply_intervention(root,{'kind':'remove_node','node':3})
        self.assertFalse(connected(injured,INP[0],OUT[0]))
        from genesis_resilience import advance
        for _ in range(12):
            if not injured.active_pairs():break
            advance(injured)
            if INP[0] in injured.agents and OUT[0] in injured.agents:
                self.assertFalse(connected(injured,INP[0],OUT[0]))

    def test_two_sided_reservoir_has_actual_preexisting_bypass(self):
        for seed in range(12):
            root,meta=grow_reservoir(self.base,seed=seed,two_sided=True)
            injured=apply_intervention(root,{'kind':'remove_node','node':3})
            self.assertTrue(connected(injured,INP[0],OUT[0]))
            self.assertEqual(len(meta['links']),2)

    def test_existing_laws_do_not_merge_disconnected_origins(self):
        world=random_net(77,n_agents=6,capacity=128,fuel=200)
        p=world.new_agent('gamma')
        q=world.new_agent('delta')
        world.connect((p,0),(q,0))
        self.assertGreaterEqual(len(components(world)),2)
        for sched in ('min','max','random'):
            self.assertGreaterEqual(connectivity_theorem_check(world,horizon=30,scheduler=sched,seed=3)['steps_verified'],1)

    def test_no_external_repair_in_native_world_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'w.sqlite'
            results=archive_witnesses(self.base,path)
            self.assertEqual(len(results),3)
            for v in results.values():
                self.assertTrue(v['verified_history']['verified'])
            verify_witnesses(self.base,{'archive_verification':results},path)
            with UniverseArchive(path) as archive:
                rows=archive.db.execute('SELECT payload_json FROM events WHERE seq>0').fetchall()
                self.assertTrue(all(json.loads(r[0]).get('action')=='rewrite' for r in rows))

    def test_selected_loss_is_real_and_no_recovery_claim(self):
        for two_sided in (False,True):
            trial=paired_trial(self.base,seed=0,two_sided=two_sided)
            self.assertTrue(trial['initial_loss_demonstrated'])
            self.assertFalse(trial['candidate_delayed_compensation'])

    def test_report_is_reproducible_and_tamper_detected(self):
        r=produce_report(self.base,self.g004,trials=2,steps=24)
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'w.sqlite'
            r['archive_verification']=archive_witnesses(self.base,path)
            r['manifest_hash']=digest({k:v for k,v in r.items() if k!='manifest_hash'})
            result=verify_report(r,SOURCE,path)
            self.assertTrue(result['verified'])
            r['critical_node']=99
            with self.assertRaises(AssertionError):
                verify_report(r,SOURCE,path)

if __name__=='__main__':unittest.main()
