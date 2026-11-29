"""G-009 regression, relabel equivariance, negative controls and archive tests."""
import json
import tempfile
import unittest
from pathlib import Path

from genesis_invariant import (MarkedWorld, MarkedArchive, archived_witness,
     probe_recovery, sham_recovery, screen, seed_141, snapshot_assay, relabel_experiment)
from genesis_resilience import apply_intervention

class G009Tests(unittest.TestCase):
    def setUp(self):
        self.base=seed_141();self.i=(2,0);self.o=(8,2)

    def test_inherited_reference_function(self):
        x=snapshot_assay(self.base,self.i,self.o)
        self.assertEqual(x,{'min':[False,False,True],'max':[False,False,True]})

    def test_critical_material_loss_disables_function(self):
        x=apply_intervention(self.base,{'kind':'remove_node','node':5})
        self.assertEqual(snapshot_assay(x,self.i,self.o),
                         {'min':[False,False,False],'max':[False,False,False]})

    def test_initial_marks_unique(self):
        x=MarkedWorld.start(self.base,7)
        self.assertEqual(len(x.marks),len(set(x.marks.values())))
        self.assertEqual(len(x.locations),len(x.u.agents))

    def test_marked_state_roundtrip(self):
        x=MarkedWorld.start(self.base,7)
        self.assertEqual(MarkedWorld.from_state(x.state()).state(),x.state())

    def test_numerical_relabel_does_not_change_physical_state(self):
        x=MarkedWorld.start(self.base,7)
        original=x.structural_signature()
        for seed in range(32):
            y,_=x.relabel(seed)
            self.assertEqual(y.structural_signature(),original)

    def test_randomized_relabel_trajectory_invariant(self):
        self.assertEqual(relabel_experiment(seeds=32)['exact_matches'],32)

    def test_relabel_selected_function_preserved(self):
        src=probe_recovery(self.base,self.i,self.o,remove=5,material='epsilon',
                           pulses=2,markseed=12)
        for n in range(16):
            changed=probe_recovery(self.base,self.i,self.o,remove=5,material='epsilon',
                                   pulses=2,markseed=12,relabel_seed=n)
            self.assertEqual(src['signature'],changed['signature'])
            self.assertEqual(src['assay'],changed['assay'])

    def test_no_contact_does_not_restore(self):
        x=probe_recovery(self.base,self.i,self.o,remove=5,material='epsilon',
                          pulses=2,markseed=12,contact=False)
        self.assertNotEqual(x['assay'],snapshot_assay(self.base,self.i,self.o))
        self.assertEqual(x['contacts'],0)

    def test_sham_contact_restores_without_resource(self):
        x=sham_recovery(self.base,self.i,self.o,remove=5,pulses=1,markseed=12)
        self.assertEqual(x['assay'],snapshot_assay(self.base,self.i,self.o))
        self.assertEqual(x['contacts'],1)

    def test_single_supplied_pulse_restores_without_mixed_rewrite(self):
        x=probe_recovery(self.base,self.i,self.o,remove=5,material='epsilon',
                          pulses=1,markseed=12)
        self.assertEqual(x['assay'],snapshot_assay(self.base,self.i,self.o))
        self.assertEqual(x['resource_mixed_rewrites'],0)

    def test_two_pulses_include_resource_rewrite_but_not_causation(self):
        x=probe_recovery(self.base,self.i,self.o,remove=5,material='epsilon',
                          pulses=2,markseed=12)
        self.assertGreaterEqual(x['resource_mixed_rewrites'],1)
        self.assertEqual(x['assay'],snapshot_assay(self.base,self.i,self.o))
        self.assertEqual(sham_recovery(self.base,self.i,self.o,remove=5,
                                      pulses=2,markseed=12)['assay'],x['assay'])

    def test_screen_records_no_resource_dependent_matches(self):
        r=screen(marks=16,windows=12,pulse_limit=3)
        self.assertEqual(r['counts']['trials'],720)
        self.assertEqual(r['counts']['apparent_restorations'],7)
        self.assertEqual(r['counts']['resource_dependent_restorations'],0)
        self.assertTrue(all(row['sham_assay']==r['reference_assay']
                            for row in r['apparent_rows']))

    def test_invalid_supply(self):
        x=MarkedWorld.start(self.base,7)
        with self.assertRaises(ValueError):x.supply('life')

    def test_archive_full_replay(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'world.sqlite'
            result=archived_witness(db)
            self.assertEqual(sorted(result),['isolated','sham','supplied'])
            with MarkedArchive(db) as a:
                self.assertTrue(all(a.verify(k)['verified'] for k in result))

    def test_archive_detects_history_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'world.sqlite';archived_witness(db)
            with MarkedArchive(db) as a:
                a.db.execute("UPDATE events SET event=? WHERE name='sham' AND seq=1",('"forged"',))
                a.db.commit()
                with self.assertRaises((AssertionError,TypeError,AttributeError)):
                    a.verify('sham')

    def test_archive_detects_world_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/'world.sqlite';archived_witness(db)
            with MarkedArchive(db) as a:
                a.db.execute("UPDATE worlds SET state='{}' WHERE name='supplied'")
                a.db.commit()
                with self.assertRaises(AssertionError):a.verify('supplied')

if __name__=='__main__':unittest.main()
