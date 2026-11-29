"""G-008 independent tests: native physics remains unchanged."""
import json
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path
from genesis_kernel import Universe, digest
from genesis_assimilation import (PulseArchive, base_world, trial, sufficient_signal,
                                   screen, relabel_world, relabel_holdout,
                                   build_report, verify_report)


def source(): return base_world(218)


class AssimilationTests(unittest.TestCase):
    def test_original_world_does_not_change(self):
        w=source(); old=digest(w.state())
        for symbol in ('gamma','delta','epsilon'):
            trial(w,symbol,True)
        self.assertEqual(digest(w.state()),old)

    def test_closed_world_cannot_mix_origins(self):
        for symbol in ('gamma','delta','epsilon'):
            exp=trial(source(),symbol,False)
            self.assertEqual(exp['contacts'],0)
            self.assertEqual(exp['cross_origin_rewrites'],0)
            self.assertEqual(exp['mixed_descendants_final'],0)
            self.assertEqual([x['steps'] for x in exp['phases']],[10,0])

    def test_selected_epsilon_reactivation_is_finite(self):
        e=trial(source(),'epsilon',True)
        self.assertEqual([x['steps'] for x in e['phases']],[15,13])
        self.assertEqual(e['contacts'],2)
        self.assertEqual(e['cross_origin_rewrites'],18)
        self.assertEqual(e['mixed_descendants_final'],5)
        self.assertEqual(e['remaining_original_nodes'],0)
        self.assertEqual(e['final_active_pairs'],0)
        self.assertTrue(sufficient_signal(trial(source(),'epsilon',False),e))

    def test_resource_symbol_changes_trajectory(self):
        assert_pairs={
            'gamma':[14,1], 'delta':[11,8], 'epsilon':[15,13]}
        for symbol,expected in assert_pairs.items():
            r=trial(source(),symbol,True)
            self.assertEqual([p['steps'] for p in r['phases']],expected)

    def test_trace_contains_only_original_rewrites(self):
        e=trial(source(),'epsilon',True,detailed=True)
        canonical={'gamma-gamma','gamma-delta','gamma-epsilon',
                   'delta-delta','delta-epsilon','epsilon-epsilon'}
        self.assertEqual(len(e['rewrite_trace']),28)
        self.assertTrue(all(event['action']['action']=='rewrite' and
                            event['action']['rule'] in canonical for event in e['rewrite_trace']))

    def test_eight_pulses_do_not_establish_self_maintenance(self):
        r=trial(source(),'epsilon',True,pulses=8)
        self.assertEqual([p['steps'] for p in r['phases']],[15,13,7,1,0,1,0,1])
        self.assertEqual(r['final_agents'],0)
        self.assertEqual(r['mixed_descendants_final'],0)

    def test_two_extreme_rewrite_schedulers(self):
        for scheduler in ('min','max'):
            ctrl=trial(source(),'epsilon',False,scheduler=scheduler)
            e=trial(source(),'epsilon',True,scheduler=scheduler)
            self.assertTrue(sufficient_signal(ctrl,e))

    def test_random_schedule_repeatability(self):
        for sd in range(8):
            a=trial(source(),'epsilon',True,scheduler='random',scheduler_seed=sd)
            b=trial(source(),'epsilon',True,scheduler='random',scheduler_seed=sd)
            self.assertEqual(a,b)
            self.assertTrue(sufficient_signal(trial(source(),'epsilon',False,
                scheduler='random',scheduler_seed=sd),a))

    def test_relabel_changes_id_biased_contacts(self):
        w=source()
        self.assertEqual(len(relabel_world(w,0).agents),len(w.agents))
        outcome=relabel_holdout(w,'epsilon',window=24,checks=64)
        self.assertEqual(outcome['positive'],44)
        self.assertEqual(outcome['total'],64)

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError): trial(source(),'invalid',True)
        with self.assertRaises(ValueError): trial(source(),'gamma',True,pulses=0)
        with self.assertRaises(ValueError): trial(source(),'gamma',True,window=0)
        with self.assertRaises(ValueError): trial(source(),'gamma',True,scheduler='bad')

    def test_search_has_predeclared_eligibility(self):
        r=screen(seeds=240)
        self.assertEqual(r['counts']['generated'],240)
        self.assertEqual(r['best']['seed'],218)
        self.assertEqual(r['best']['symbol'],'epsilon')
        self.assertGreater(r['counts']['assays'],0)

    def test_archive_replays_supplies_contacts_and_rewrites(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'ev.sqlite'
            with PulseArchive(db) as arc:
                t=trial(source(),'epsilon',True,archive=arc,name='a')
                check=arc.verify('a')
            self.assertTrue(check['verified'])
            self.assertEqual(check['events'],1+2*2+t['total_rewrites'])
            self.assertEqual(check['contacts'],2)

    def test_archive_rejects_forged_action(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'ev.sqlite'
            with PulseArchive(db) as arc:
                trial(source(),'epsilon',True,archive=arc,name='a')
                arc.db.execute('UPDATE events SET event_json=? WHERE name=? AND seq=1',
                               (json.dumps({'action':'supply','symbol':'delta','node':9,'site':0}),'a'))
                arc.db.commit()
                with self.assertRaises(AssertionError):arc.verify('a')

    def test_archive_rejects_mutated_world_state(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'ev.sqlite'
            with PulseArchive(db) as arc:
                trial(source(),'epsilon',False,archive=arc,name='a')
                arc.db.execute('UPDATE worlds SET state_json=? WHERE name=?',('{}','a'))
                arc.db.commit()
                with self.assertRaises(AssertionError):arc.verify('a')

    def test_short_report_roundtrip_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'ev.sqlite'
            r=build_report(seeds=240,db=db)
            self.assertTrue(verify_report(r,db)['verified'])
            r['selected_source_hash']='forgery'
            with self.assertRaises(AssertionError):verify_report(r,db)

    def test_supply_explicit_not_a_native_rewrite(self):
        with tempfile.TemporaryDirectory() as td:
            with PulseArchive(Path(td)/'ev.sqlite') as arc:
                trial(source(),'delta',True,archive=arc,name='one')
                actions=[json.loads(r[0])['action'] for r in arc.db.execute(
                    'SELECT event_json FROM events WHERE name=? ORDER BY seq',('one',))]
                self.assertEqual(actions.count('supply'),2)
                self.assertEqual(actions.count('encounter'),2)
                self.assertEqual(actions.count('rewrite'),19)

if __name__=='__main__':unittest.main()
