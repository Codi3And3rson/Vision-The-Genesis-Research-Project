"""G-006 invariants, independent controls, and tamper-evident archival replay."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from genesis_contact import (ContactArchive, ContactWorld, add_unconnected_resource,
                             run_experiment, stable_archive_witnesses, verify_report)
from genesis_kernel import Universe, digest, ARITY
from genesis_recovery import (CRITICAL_NODE, INP, OUT, connected, load_source)
from genesis_resilience import apply_intervention

HERE=Path(__file__).parent


def two_disconnected(symbol1='gamma',symbol2='delta',capacity=64):
    u=Universe(capacity=capacity,fuel=40)
    a=u.new_agent(symbol1)
    b=u.new_agent(symbol2)
    return u,a,b


class ContactPhysicsTests(unittest.TestCase):
    def test_contact_links_independent_components_at_same_cell(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,mobility=0)
        ev=w.encounter()
        self.assertEqual(ev['edge'],[[a,0],[b,0]])
        self.assertEqual(w.u.active_pairs(),[(a,b)])
        self.assertEqual(w.contacts,1)
        self.assertEqual(w.u.fuel,39)
        self.assertEqual(w.u.tick,1)

    def test_contact_then_all_original_gamma_delta_rewrite(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,mobility=0)
        w.encounter()
        step=w.rewrite([a,b])
        self.assertEqual(step['rule'],'gamma-delta')
        self.assertEqual(len(w.u.agents),4)
        self.assertEqual(w.contacts,1)

    def test_no_contact_closed_world_even_if_collocated(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,contact_enabled=False,mobility=0)
        self.assertIsNone(w.encounter()['edge'])
        self.assertFalse(connected(w.u,a,b))

    def test_no_contact_when_separated_and_static(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:4},seed=1,cells=5,mobility=0)
        for _ in range(10):
            self.assertIsNone(w.encounter()['edge'])
        self.assertFalse(connected(w.u,a,b))

    def test_contact_requires_free_ports(self):
        u=Universe(capacity=10,fuel=10)
        a,b=u.new_agent('epsilon'),u.new_agent('epsilon')
        c,d=u.new_agent('epsilon'),u.new_agent('epsilon')
        u.connect((a,0),(b,0))
        u.connect((c,0),(d,0))
        w=ContactWorld(u,{a:0,b:0,c:0,d:0},cells=5,mobility=0)
        self.assertIsNone(w.encounter()['edge'])
        self.assertEqual(len(w.u.wires)//2,2)

    def test_contact_works_without_preferring_symbols_or_repair_nodes(self):
        for first in ('epsilon','gamma','delta'):
            for second in ('epsilon','gamma','delta'):
                u,a,b=two_disconnected(first,second)
                w=ContactWorld(u,{a:0,b:0},cells=5,mobility=0)
                self.assertEqual(w.encounter()['edge'],[[a,0],[b,0]])

    def test_rewrite_positions_follow_new_nodes(self):
        u,a,b=two_disconnected()
        u.connect((a,0),(b,0))
        w=ContactWorld(u,{a:2,b:2},cells=5,mobility=0)
        w.rewrite([a,b])
        self.assertEqual(set(w.locations),set(w.u.agents))
        self.assertEqual(set(w.locations.values()),{2})

    def test_invalid_locations_rejected(self):
        u,a,b=two_disconnected()
        with self.assertRaises(AssertionError):
            ContactWorld(u,{a:1,b:6},cells=5).validate()
        u.connect((a,0),(b,0))
        with self.assertRaises(AssertionError):
            ContactWorld(u,{a:0,b:1},cells=5).validate()

    def test_h0_and_h1_initial_state_equal_except_contact_switch(self):
        u,a,b=two_disconnected()
        h0=ContactWorld.begin(u,seed=17,contact_enabled=False)
        h1=ContactWorld.begin(u,seed=17,contact_enabled=True)
        self.assertEqual(h0.locations,h1.locations)
        self.assertEqual(h0.u.state(),h1.u.state())

    def test_source_critical_loss_remains_real(self):
        base,_=load_source(HERE/'functional_report.json')
        injured=apply_intervention(base,{'kind':'remove_node','node':CRITICAL_NODE})
        self.assertFalse(connected(injured, INP[0],OUT[0]))

    def test_archive_contact_replay_and_provenance(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,mobility=0)
        with tempfile.TemporaryDirectory() as d:
            with ContactArchive(Path(d)/'w.sqlite') as archive:
                archive.initialize('contact',w)
                e=w.encounter();archive.commit('contact',w,e)
                e=w.rewrite([a,b]);archive.commit('contact',w,e)
                v=archive.verify('contact')
                self.assertEqual(v['events'],3)
                self.assertEqual(v['contacts'],1)
                self.assertTrue(v['verified'])

    def test_archive_rejects_forged_contact(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,mobility=0)
        with tempfile.TemporaryDirectory() as d:
            with ContactArchive(Path(d)/'w.sqlite') as archive:
                archive.initialize('w',w)
                e=w.encounter()
                fake={'action':'encounter','edge':[[b,0],[a,0]]}
                with self.assertRaises(ValueError):
                    archive.commit('w',w,fake)
                archive.commit('w',w,e)
                self.assertTrue(archive.verify('w')['verified'])

    def test_archive_detects_modified_event_even_if_hash_recomputed(self):
        u,a,b=two_disconnected()
        w=ContactWorld(u,{a:0,b:0},seed=1,cells=5,mobility=0)
        with tempfile.TemporaryDirectory() as d:
            with ContactArchive(Path(d)/'w.sqlite') as archive:
                archive.initialize('w',w)
                e=w.encounter();archive.commit('w',w,e)
                stored=archive.db.execute("SELECT state_hash,previous_hash FROM events WHERE name='w' AND seq=1").fetchone()
                forged={'action':'encounter','edge':None}
                forged_hash=archive.hash_event(stored[1],stored[0],forged)
                archive.db.execute("UPDATE events SET event_json=?,event_hash=? WHERE name='w' AND seq=1",
                                   (json.dumps(forged),forged_hash))
                archive.db.commit()
                with self.assertRaises(AssertionError):
                    archive.verify('w')

    def test_contact_consistent_under_seeded_rerun(self):
        x=run_experiment(HERE/'functional_report.json',seeds=2,epochs=48)
        y=run_experiment(HERE/'functional_report.json',seeds=2,epochs=48)
        self.assertEqual(x,y)
        self.assertEqual(x['summary']['closed_arm_new_edges'],0)

    def test_replay_report_and_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            db=p/'archive.sqlite'
            report=run_experiment(HERE/'functional_report.json',seeds=1,epochs=48)
            report['archive_verification']=stable_archive_witnesses(HERE/'functional_report.json',db,epochs=5)
            report['manifest_hash']=digest(report)
            self.assertTrue(verify_report(report,HERE/'functional_report.json',db)['verified'])
            report['summary']['paired_trials']=999
            with self.assertRaises(AssertionError):
                verify_report(report,HERE/'functional_report.json',db)


if __name__=='__main__':
    unittest.main()
