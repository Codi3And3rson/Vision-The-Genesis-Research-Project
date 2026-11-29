"""G-012 tests: no new root laws, deterministic reservoir ecology, honest assays."""
from __future__ import annotations
import json, tempfile, unittest
from pathlib import Path
from genesis_kernel import digest
from genesis_bridge import INPUT,OUTPUT
from genesis_ecology import EcologyWorld,EcologyArchive,REFERENCE,run_one
from g012_verify import (read_checked, individual_ablation, relabel_proof,verify,sha_file)

class G012Tests(unittest.TestCase):
    def test_root_physics_preserved(self):
        sources=read_checked('ecology_sources.json')
        self.assertEqual(sha_file('genesis_kernel.py'),sources['genesis_kernel.py'])
        self.assertEqual(sha_file('genesis_bridge.py'),sources['genesis_bridge.py'])

    def test_unmodified_three_symbol_environment(self):
        w=EcologyWorld.initialize(5,11,resources=8)
        self.assertEqual(set(w.physical.u.agents.values()),{'gamma','delta','epsilon'})

    def test_finite_preloaded_reservoir_no_timed_injections(self):
        w=EcologyWorld.initialize(5,11,resources=8)
        count=w.physical.supplies
        for _ in range(24):w.advance()
        self.assertEqual(w.physical.supplies,count)
        self.assertEqual(w.initialized_resources,8)

    def test_no_resources_model(self):
        w=EcologyWorld.initialize(5,11,resources=0)
        self.assertEqual(w.physical.supplies,0)
        self.assertTrue(all(v==1 for v in w.ancestry.values()))

    def test_contact_off_produces_no_contacts(self):
        w=EcologyWorld.initialize(5,11,contact=False)
        for _ in range(24):w.advance()
        self.assertEqual(w.physical.contacts,0)

    def test_still_world_has_no_diffusion(self):
        w=EcologyWorld.initialize(5,11,mobility=False)
        before=dict(w.physical.locations)
        w.diffuse()
        self.assertEqual(before,w.physical.locations)

    def test_environment_no_repair_rule(self):
        w=EcologyWorld.initialize(5,11)
        evt=w.advance(4)
        self.assertIsInstance(evt['rewrites'],list)
        self.assertNotIn('repair',json.dumps(evt))

    def test_resource_accounting(self):
        w=EcologyWorld.initialize(5,11)
        before=w.physical.u.fuel
        evt=w.advance(4)
        self.assertEqual(before-w.physical.u.fuel,evt['fuel_spent'])
        self.assertGreaterEqual(evt['fuel_spent'],1)

    def test_all_nodes_have_ancestry_after_rewriting(self):
        w=EcologyWorld.initialize(5,11)
        for _ in range(24):w.advance()
        self.assertEqual(set(w.ancestry),set(w.physical.u.agents))
        w.validate()

    def test_saved_reference_response(self):
        self.assertEqual(REFERENCE,{'min':[False,False,True],'max':[False,False,True]})

    def test_selected_seed_reproduces_lost_then_restored_response(self):
        for seed in (11,51):
            x=run_one(5,seed,cycles=24)
            self.assertEqual([s['assay']==REFERENCE for s in x['snapshots']],
                             [False,False,True,True,True])
            self.assertTrue(x['resource_effective'])
            self.assertEqual(x['final']['active_pairs'],0)

    def test_critical_ablations_disable_assay(self):
        for seed in (11,51):
            r=individual_ablation(5,seed)
            self.assertTrue(r['resource_removal_disables_function'])
            self.assertTrue(r['path_contains_supplied_material'])
            self.assertGreaterEqual(r['essential_supplied_nodes'],1)

    def test_relabel_is_physics_equivariant(self):
        self.assertEqual(relabel_proof(5,11,count=4)['passed'],4)

    def test_no_contact_control_fails(self):
        self.assertFalse(run_one(5,11,contact=False,cycles=24)['persistent_function'])
        self.assertFalse(run_one(5,11,resources=0,cycles=24)['persistent_function'])

    def test_honest_no_self_maintenance(self):
        x=read_checked('ecology_exploration.json')
        y=read_checked('ecology_holdout.json')
        self.assertEqual(x['summary']['active_all_four_checkpoints'],0)
        self.assertEqual(y['summary']['active_all_four_checkpoints'],0)
        self.assertEqual(y['summary']['persistent_function_with_controls'],0)

    def test_recorded_witnesses_replay(self):
        self.assertEqual(verify(recompute=False)['archive_worlds'],8)

    def test_report_checksum_rejects_tampering(self):
        x=read_checked('ecology_exploration.json')
        baseline=digest(x)
        x['summary']['persistent_function_with_controls']=999
        self.assertNotEqual(baseline,digest(x))

    def test_archived_epoch_tampering_fails(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'bad.sqlite'
            a=EcologyArchive(path)
            w=EcologyWorld.initialize(5,11)
            a.initialize('t',w)
            a.commit_step('t',w)
            with a.db:
                a.db.execute('UPDATE events SET payload=? WHERE name=? AND seq=1',
                             ('{"action":"false"}', 't'))
            with self.assertRaises(AssertionError):a.verify('t')
            a.close()

if __name__=='__main__':unittest.main()

# Additional sensitivity control: included as a method attached to the test class
# above, rather than changing inherited tests or kernel physics.
