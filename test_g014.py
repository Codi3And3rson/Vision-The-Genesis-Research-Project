"""Pre-injury functional truth, recycling accounting, causal controls, replay."""
import copy
import tempfile
import sqlite3
import unittest
from pathlib import Path

from genesis_ecology import REFERENCE
from genesis_bridge import INPUT, OUTPUT
from genesis_kernel import ARITY
from g014_continuity import CycleWorld, trial, screen, verify_witness
from g014_archive import create as archive_create, verify as archive_verify


class G014Tests(unittest.TestCase):
    def test_all_selected_damage_nodes_start_functioning(self):
        for node in (1, 3, 4, 5):
            w = CycleWorld.start(node, 11)
            self.assertEqual(w.injuries[0]['before'], REFERENCE)
            self.assertNotEqual(w.injuries[0]['after'], REFERENCE)
            self.assertTrue(w.injuries[0]['loss_confirmed'])

    def test_starting_condition_has_zero_rewrite_events(self):
        w = CycleWorld.start(5, 11)
        self.assertEqual(w.ecology.native_rewrites, 0)
        self.assertEqual(w.ecology.cycles, 0)
        self.assertEqual(len(w.injuries), 1)

    def test_damaged_graph_retains_input_and_output_anchors(self):
        w = CycleWorld.start(5, 11)
        self.assertIn(INPUT[0], w.ecology.physical.u.agents)
        self.assertIn(OUTPUT[0], w.ecology.physical.u.agents)

    def test_recycling_stock_ledger_never_creates_tokens(self):
        w = CycleWorld.start(5, 11, stock=12)
        for _ in range(25):
            w.advance()
            self.assertEqual(w.initial_stock + w.collected, w.released + len(w.inventory))

    def test_environment_energy_never_replenishes_itself(self):
        w = CycleWorld.start(5, 11)
        for _ in range(25):
            w.advance()
            self.assertEqual(w.energy + w.energy_spent, 80)
            self.assertGreaterEqual(w.energy, 0)

    def test_zero_stock_stays_zero_without_recycling(self):
        w = CycleWorld.start(5, 11, starting=0, stock=0, recycle=False)
        for _ in range(12):w.advance()
        self.assertEqual(w.released, 0)
        self.assertEqual(w.collected, 0)
        self.assertEqual(w.inventory, [])

    def test_no_contact_still_has_initial_verified_loss(self):
        r = trial(5, 11, contact=False, epochs=12)
        self.assertTrue(r['verified_initial_loss'])
        self.assertEqual(r['metrics']['contacts'], 0)

    def test_collect_cannot_run_if_disabled(self):
        w = CycleWorld.start(5, 11, recycle=False)
        for _ in range(12):w.advance()
        self.assertEqual(w.collected, 0)

    def test_full_and_no_reissue_recover_before_material_return(self):
        a = trial(1, 30)
        b = trial(1, 30, reissue=False)
        self.assertTrue(a['recovered'])
        self.assertTrue(b['recovered'])
        self.assertFalse(a['recovery_after_recycled_release'])
        self.assertFalse(b['recovery_after_recycled_release'])
        self.assertFalse(trial(1,30,recycle=False)['recovered'])

    def test_reissue_block_never_puts_collected_material_back(self):
        w = CycleWorld.start(1, 30, reissue=False)
        for _ in range(32):w.advance()
        self.assertGreater(w.collected, 0)
        self.assertEqual(w.recycled_releases, 0)

    def test_collector_only_targets_isolated_singletons(self):
        w = CycleWorld.start(1,30)
        for _ in range(6):
            ev = w.advance()
            if ev['collected']:
                self.assertIn(ev['collected']['symbol'], ARITY)
                self.assertNotIn(ev['collected']['mark'], w.ecology.physical.marks.values())
                return
        self.fail('Expected collector example absent')

    def test_roundtrip_state_and_replay(self):
        a = CycleWorld.start(1,30)
        for _ in range(7):a.advance()
        b = CycleWorld.restore(a.state())
        self.assertEqual(a.state(),b.state())
        for _ in range(9):self.assertEqual(a.advance(), b.advance())

    def test_reproducible_witness(self):
        a = trial(1,30,record=True)
        self.assertEqual(a,trial(1,30,record=True))
        self.assertEqual(verify_witness(a)['events'],32)

    def test_detect_modified_replay_event(self):
        a = trial(1,30,epochs=8,record=True,injuries_at=())
        a['events'][1]['epoch'] = -2
        with self.assertRaises(AssertionError):verify_witness(a)

    def test_independent_sqlite_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            import json
            w = trial(1,30,record=True,epochs=8,injuries_at=())
            # Archives use the default scheduled 12/24 damage protocol;
            # within 8 epochs the schedules do not differ.
            source = Path(tmp)/'witness.json'; db = Path(tmp)/'world.sqlite'
            source.write_text(json.dumps(w))
            self.assertTrue(archive_create(db,source)['verified'])
            self.assertEqual(archive_verify(db)['events'],9)

    def test_sqlite_tamper_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            import json
            source = Path(tmp)/'witness.json'; db = Path(tmp)/'world.sqlite'
            source.write_text(json.dumps(trial(1,30,record=True,epochs=4)))
            archive_create(db,source)
            with sqlite3.connect(db) as conn:
                conn.execute('UPDATE events SET checksum=? WHERE seq=2', ('0'*64,))
            with self.assertRaises(AssertionError):archive_verify(db)

    def test_screen_has_no_automatic_repair_claim(self):
        s=screen(0,2,damages=(1,),epochs=12)
        self.assertEqual(s['summary']['world_runs'],10)
        self.assertEqual(s['summary']['verified_initial_losses'],10)
        self.assertEqual(s,screen(0,2,damages=(1,),epochs=12))

    def test_later_injury_requires_current_function(self):
        w=CycleWorld.start(1,30)
        result=w.later_injury()
        self.assertFalse(result['attempted'])
        self.assertEqual(result['reason'],'function_not_operating')

    def test_id_relabel_invariant_physical_evolution(self):
        original=CycleWorld.start(1,30)
        for seed in (0,3,7,10):
            a=CycleWorld.restore(original.state())
            shifted=a.ecology.relabel(seed)
            b=CycleWorld(shifted, inventory=a.inventory, initial_stock=a.initial_stock,
                         recycle=a.recycle, reissue=a.reissue, interval=a.interval,
                         damage=a.damage, source_seed=a.source_seed,
                         injuries=a.injuries)
            for _ in range(8):
                a.advance(); b.advance()
                self.assertEqual(a.ecology.physical.structural_signature(),
                                 b.ecology.physical.structural_signature())
                self.assertEqual(a.ecology.assay(),b.ecology.assay())
                self.assertEqual(a.inventory,b.inventory)

if __name__ == '__main__': unittest.main()
