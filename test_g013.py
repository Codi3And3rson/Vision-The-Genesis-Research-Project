"""G-013 finite ambient-flow laboratory regression tests."""
import unittest
from genesis_kernel import digest
from genesis_ecology import REFERENCE
from g013_flux import FluxWorld, trial, verify_witness, screen

class FluxTests(unittest.TestCase):
    def test_starts_with_finite_pool(self):
        w=FluxWorld.start(5,11,reserve=24)
        self.assertEqual(w.reserve,24)
        self.assertEqual(w.births,0)
        self.assertEqual(w.world.initialized_resources,8)

    def test_releases_are_accounted_and_finite(self):
        w=FluxWorld.start(5,11,reserve=4,interval=1,damage_at=())
        for _ in range(20):w.advance(0)
        self.assertEqual(w.reserve,0)
        self.assertEqual(w.births,4)
        self.assertEqual(w.energy_for_release,4)
        self.assertEqual(w.world.physical.supplies,12)

    def test_no_flow_preserves_reserve(self):
        w=FluxWorld.start(5,11,flow=False,damage_at=())
        for _ in range(6):w.advance(0)
        self.assertEqual(w.reserve,24)
        self.assertEqual(w.births,0)

    def test_frontload_accounting(self):
        w=FluxWorld.start(5,11,frontload=True,damage_at=())
        self.assertEqual(w.births,24)
        self.assertEqual(w.reserve,0)
        self.assertEqual(w.world.physical.supplies,32)

    def test_no_contact_still_has_ambient_release(self):
        w=FluxWorld.start(5,11,contact=False,interval=1,damage_at=())
        for _ in range(3):w.advance(0)
        self.assertEqual(w.world.physical.contacts,0)
        self.assertEqual(w.births,3)

    def test_same_microseed_replays(self):
        a=trial(5,11,epochs=12,record=True,damage_at=())
        b=trial(5,11,epochs=12,record=True,damage_at=())
        self.assertEqual(a,b)
        self.assertTrue(verify_witness(a)['verified'])

    def test_state_snapshot_roundtrip(self):
        w=FluxWorld.start(5,11,damage_at=())
        for _ in range(7):w.advance()
        x=FluxWorld.restore(w.state())
        self.assertEqual(x.state(),w.state())
        for _ in range(5):self.assertEqual(x.advance(),w.advance())

    def test_damage_is_external_and_auditable(self):
        w=FluxWorld.start(5,11,damage_at=(3,))
        for _ in range(3):w.advance()
        self.assertEqual(len(w.removals),1)
        self.assertEqual(w.removals[0]['epoch'],3)
        self.assertIn('lost_function',w.removals[0])

    def test_base_laws_are_unmodified(self):
        import genesis_kernel
        self.assertEqual(set(genesis_kernel.ARITY),{'gamma','delta','epsilon'})
        self.assertEqual(len(genesis_kernel.ARITY),3)

    def test_report_rejects_mutated_log(self):
        r=trial(5,11,epochs=5,record=True,damage_at=())
        r['events'][0]['reserve']=-1
        with self.assertRaises(AssertionError):verify_witness(r)

    def test_cannot_supply_infinite_resources(self):
        with self.assertRaises(ValueError):FluxWorld.start(5,11,reserve=49)
        with self.assertRaises(ValueError):FluxWorld.start(5,11,reserve=41,starting=8)

    def test_trace_stores_exact_laws(self):
        w=FluxWorld.start(5,11,interval=1,damage_at=())
        event=w.advance()
        self.assertTrue(set(event['physics']['rewrites']).issubset({
            'gamma-gamma','gamma-delta','gamma-epsilon',
            'delta-delta','delta-epsilon','epsilon-epsilon'}))

    def test_functional_loss_gate(self):
        r=trial(5,11,epochs=25,damage_at=(20,))
        self.assertEqual(len(r['repaired_after_loss']),1)
        if not r['injuries'][0]['lost_function']:
            self.assertFalse(r['repaired_after_loss'][0])

    def test_small_screen_determinism(self):
        a=screen(1,1,damages=(5,),epochs=8)
        self.assertEqual(a,screen(1,1,damages=(5,),epochs=8))
        self.assertEqual(a['summary']['world_conditions'],1)
        self.assertEqual(a['summary']['arms'],4)

    def test_zero_reserve_no_releases(self):
        w=FluxWorld.start(5,11,reserve=0,damage_at=())
        for _ in range(10):w.advance()
        self.assertEqual(w.births,0)
        self.assertEqual(w.reserve,0)

if __name__=='__main__':unittest.main()

class FurtherFluxTests(unittest.TestCase):
    def test_initial_snapshot_does_not_mutate_during_damage(self):
        r=trial(5,11,epochs=24,record=True,damage_at=(20,))
        self.assertEqual(r['initial_state']['removals'],[])
        self.assertEqual(len(r['final_state']['removals']),1)
        self.assertTrue(verify_witness(r)['verified'])

    def test_physical_mark_equivariance_under_node_relabelling(self):
        original=FluxWorld.start(5,11,damage_at=())
        for i in range(8):
            a=FluxWorld.restore(original.state())
            b=FluxWorld(a.world.relabel(i), reserve=a.reserve,
                        starting_reserve=a.starting_reserve, flow=a.flow,
                        interval=a.interval, damage_at=a.damage_at,
                        births=a.births, energy_for_release=a.energy_for_release)
            for _ in range(8):
                a.advance();b.advance()
                self.assertEqual(a.world.physical.structural_signature(),
                                 b.world.physical.structural_signature())
                self.assertEqual(a.world.assay(),b.world.assay())
