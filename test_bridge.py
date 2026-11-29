"""G-010 tests; inherited 109 tests remain unchanged."""
import json
import tempfile
import unittest
from pathlib import Path
from genesis_bridge import (
    BridgeWorld, BridgeArchive, seed_141, INPUT, OUTPUT, SYMBOLS,
    run_trial, screen, snapshot_assay, connected, label_checks,
    verify_witnesses, verify_research_manifest, path,
)
from genesis_resilience import apply_intervention
from genesis_invariant import MarkedWorld


class SpatialContactTests(unittest.TestCase):
    def test_reference_is_a_differentiating_response(self):
        self.assertEqual(snapshot_assay(seed_141(),INPUT,OUTPUT),
                         {'min':[False,False,True],'max':[False,False,True]})

    def test_chosen_damages_disable_response(self):
        reference=snapshot_assay(seed_141(),INPUT,OUTPUT)
        for n in (1,3,4,5):
            with self.subTest(node=n):
                bad=apply_intervention(seed_141(),{'kind':'remove_node','node':n})
                self.assertNotEqual(snapshot_assay(bad,INPUT,OUTPUT),reference)

    def test_two_disconnected_fragments_start_out_of_reach(self):
        x=BridgeWorld.setup(seed_141(),1,8)
        self.assertEqual(x.locations[INPUT[0]],0)
        self.assertEqual(x.locations[OUTPUT[0]],2)
        self.assertFalse(connected(x.u,INPUT[0],OUTPUT[0]))
        self.assertFalse(any(abs(x.locations[a[0]]-x.locations[b[0]])<=1
                     for a,b in [(INPUT,OUTPUT)]))

    def test_no_material_never_bridges_sides(self):
        x=BridgeWorld.setup(seed_141(),1,8)
        for i in range(10):x.encounter()
        self.assertFalse(connected(x.u,INPUT[0],OUTPUT[0]))
        self.assertEqual(x.contacts,1) # detached same-region pieces may meet

    def test_resource_can_contact_either_neighbor(self):
        for symbol in ('gamma','delta','epsilon'):
            x=BridgeWorld.setup(seed_141(),1,8)
            created=x.supply(symbol)
            self.assertEqual(x.locations[created['node']],1)
            e=x.encounter()
            self.assertIsNotNone(e['edge'])
            a,b=e['edge']
            self.assertLessEqual(abs(x.locations[a[0]]-x.locations[b[0]]),1)

    def test_original_kernel_and_contact_controller_unchanged(self):
        from hashlib import sha256
        self.assertEqual(sha256(Path('genesis_kernel.py').read_bytes()).hexdigest(),
          '67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2')
        self.assertEqual(sha256(Path('genesis_invariant.py').read_bytes()).hexdigest(),
          '8fc5809aa6c167173ba3894eb03e88be15cd07ad07e72b06fc81c53b1b72c160')

    def test_selected_candidate_matches_and_requires_material(self):
        baseline=run_trial(damage=1,material='gamma',seed=8)
        sham=run_trial(damage=1,material='gamma',seed=8,supply=False)
        isolated=run_trial(damage=1,material='gamma',seed=8,contact=False)
        ref=snapshot_assay(seed_141(),INPUT,OUTPUT)
        self.assertEqual(baseline['assay'],ref)
        self.assertNotEqual(sham['assay'],ref)
        self.assertNotEqual(isolated['assay'],ref)
        self.assertNotEqual(baseline['ablated_assay'],ref)
        self.assertEqual(baseline['grace_assay'],ref)
        self.assertTrue(baseline['mixed_path'])
        self.assertTrue(baseline['connected'])

    def test_one_witness_is_not_a_full_regeneration(self):
        result=run_trial(damage=1,material='gamma',seed=8)
        self.assertEqual(result['mixed_rewrites'],0)
        self.assertTrue(result['connected'])

    def test_relabel_preserves_physical_microstate_64_times(self):
        self.assertEqual(label_checks(count=64)['matches'],64)

    def test_holdout_seed_67_restores(self):
        ref=snapshot_assay(seed_141(),INPUT,OUTPUT)
        v=run_trial(damage=1,material='gamma',seed=67)
        self.assertEqual(v['assay'],ref)
        self.assertNotEqual(v['ablated_assay'],ref)

    def test_epsilon_does_not_create_a_bridge_in_selected_setting(self):
        ref=snapshot_assay(seed_141(),INPUT,OUTPUT)
        v=run_trial(damage=1,material='epsilon',seed=8)
        self.assertNotEqual(v['assay'],ref)

    def test_trace_replay_exact(self):
        v=run_trial(damage=1,material='gamma',seed=8,trace=True)
        x=BridgeWorld.load(v['initial_state'])
        for ev in v['events']:
            if ev['action']=='encounter':self.assertEqual(x.encounter(),ev)
            elif ev['action']=='supply':self.assertEqual(x.supply(ev['symbol']),ev)
            else:self.assertEqual(x.rewrite(tuple(ev['pair'])),ev)
        self.assertEqual(x.state(),v['final_state'])

    def test_saved_witness_archive(self):
        with BridgeArchive('bridge_world.sqlite') as archive:
            self.assertTrue(all(archive.verify(w)['verified'] for w in ('supplied','isolated','sham')))

    def test_archive_tamper_detection(self):
        import shutil
        with tempfile.TemporaryDirectory() as root:
            dest=Path(root)/'witness.sqlite'
            shutil.copyfile('bridge_world.sqlite',dest)
            with BridgeArchive(dest) as archive:
                archive.db.execute("UPDATE events SET state_hash='bad' WHERE name='supplied' AND seq=1")
                archive.db.commit()
                with self.assertRaises(AssertionError):archive.verify('supplied')

    def test_saved_report_counts(self):
        a=json.loads(Path('bridge_report.json').read_text())
        b=json.loads(Path('bridge_holdout.json').read_text())
        self.assertEqual(a['counts']['trials'],576)
        self.assertEqual(a['counts']['restored'],7)
        self.assertEqual(b['counts']['trials'],2496)
        self.assertEqual(b['counts']['restored'],28)

    def test_report_checksum_changes_if_rows_modified(self):
        from genesis_kernel import digest
        d=json.loads(Path('bridge_report.json').read_text())
        old=d.pop('sha256')
        self.assertEqual(digest(d),old)
        d['rows'][0]['matched']=not d['rows'][0]['matched']
        self.assertNotEqual(digest(d),old)

if __name__=='__main__':unittest.main()
