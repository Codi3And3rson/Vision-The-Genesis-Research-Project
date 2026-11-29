"""GENESIS Seed 0.3 experiments must never silently change Seed 0.2 physics."""
import json
import random
import tempfile
import unittest
from pathlib import Path

from genesis_explorer import canonical_structure, random_net
from genesis_kernel import Universe, UniverseArchive, digest
from genesis_resilience import (
    advance, apply_intervention, checkpoint, classify, interventions,
    longest_reentry, trace, verify,
)


class ResilienceTests(unittest.TestCase):
    def setUp(self):
        self.world = checkpoint(247, 16, capacity=256, fuel=600)

    def test_checkpoint_is_reproducible_and_active(self):
        self.assertEqual(self.world.state(), checkpoint(247, 16, capacity=256, fuel=600).state())
        self.assertTrue(self.world.active_pairs())

    def test_interventions_are_external_only_and_do_not_mutate_parent(self):
        original = json.dumps(self.world.state(), sort_keys=True)
        operations = interventions(self.world, max_swaps=6, sample_seed=199)
        self.assertTrue({"remove_node", "flip_symbol", "disconnect", "swap_wires"}.issubset({o["kind"] for o in operations}))
        for op in operations:
            v = apply_intervention(self.world, op)
            self.assertIsInstance(v, Universe)
            v.validate()
            self.assertEqual(original, json.dumps(self.world.state(), sort_keys=True))
            self.assertEqual(v.tick, self.world.tick)
            self.assertEqual(v.fuel, self.world.fuel)

    def test_one_symbol_flip_has_no_changed_port_arity(self):
        node = next(n for n, s in self.world.agents.items() if s in ("gamma", "delta"))
        child = apply_intervention(self.world, {"kind": "flip_symbol", "node": node})
        self.assertNotEqual(self.world.agents[node], child.agents[node])
        self.assertEqual(len(self.world.wires), len(child.wires))

    def test_invalid_flip_of_epsilon_rejected(self):
        node = next(n for n, s in self.world.agents.items() if s == "epsilon")
        with self.assertRaises(ValueError):
            apply_intervention(self.world, {"kind": "flip_symbol", "node": node})

    def test_removing_node_disconnects_all_attached_ports(self):
        node = sorted(self.world.agents)[0]
        child = apply_intervention(self.world, {"kind": "remove_node", "node": node})
        self.assertNotIn(node, child.agents)
        self.assertTrue(all(node != x[0] and node != y[0] for x, y in child.wires.items()))

    def test_schedulings_use_only_original_rewrite(self):
        for schedule in ("min", "max", "random"):
            w = Universe.from_state(self.world.state())
            original = self.world.state()
            rng = random.Random(31)
            e = advance(w, schedule, rng)
            self.assertEqual(e["action"], "rewrite")
            self.assertEqual(w.tick, self.world.tick + 1)
            self.assertEqual(w.fuel, self.world.fuel - 1)
            self.assertEqual(self.world.state(), original)

    def test_random_scheduler_is_seed_reproducible(self):
        a = trace(self.world, 32, "random", 555)
        b = trace(self.world, 32, "random", 555)
        self.assertEqual(a, b)

    def test_damaged_vs_control_finite_reentry(self):
        injured = apply_intervention(self.world, {"kind": "flip_symbol", "node": 38})
        self.assertNotEqual(canonical_structure(self.world), canonical_structure(injured))
        control_trace = trace(self.world, 96, "min", 0)
        injured_trace = trace(injured, 96, "min", 0)
        reentry = longest_reentry(control_trace["signatures"], injured_trace["signatures"])
        self.assertIsNotNone(reentry)
        self.assertGreaterEqual(reentry["matched_steps"], 12)
        self.assertEqual(control_trace["final_state_hash"], injured_trace["final_state_hash"])
        self.assertEqual(classify(control_trace, injured_trace, True, reentry), "structural_trajectory_reentry")

    def test_reentry_rejects_short_coincidences(self):
        self.assertIsNone(longest_reentry(["a"] * 5, ["b", "a", "a", "a"], minimum=12))
        self.assertIsNone(longest_reentry(["a"] * 20, ["b"] * 20))
        self.assertEqual(longest_reentry(["a"] * 20, ["b"] + ["a"] * 19)["matched_steps"], 19)

    def test_archive_verification_and_perturbation_provenance(self):
        original = self.world
        injured = apply_intervention(original, {"kind": "flip_symbol", "node": 38})
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "branches.sqlite"
            with UniverseArchive(db) as archive:
                a = trace(original, 20, "min", 0, archive, "control")
                b = trace(injured, 20, "min", 0, archive, "disturbed")
                self.assertEqual(archive.verify("control")["final_state_hash"], a["final_state_hash"])
                self.assertEqual(archive.verify("disturbed")["final_state_hash"], b["final_state_hash"])

    def test_report_tampering_detected(self):
        source_report = Path(__file__).with_name("resilience_report.json")
        source_db = Path(__file__).with_name("resilience_world.sqlite")
        if not source_report.exists() or not source_db.exists():
            self.skipTest("Bundled G-003 experiment artifacts not present")
        self.assertTrue(verify(str(source_db), str(source_report))["verified"])
        with tempfile.TemporaryDirectory() as folder:
            report = json.loads(source_report.read_text(encoding="utf-8"))
            report["witness"]["provenance"]["intervention"]["node"] = -999
            bad_report = Path(folder) / "corrupted.json"
            bad_report.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaises((ValueError, AssertionError)):
                verify(str(source_db), str(bad_report))

    def test_no_perturbation_added_to_kernel_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "world.sqlite"
            injured = apply_intervention(self.world, {"kind": "flip_symbol", "node": 38})
            with UniverseArchive(db) as archive:
                trace(injured, 5, "min", 0, archive, "disturbed")
                actions = [json.loads(r[0])["action"] for r in archive.db.execute(
                    "SELECT payload_json FROM events ORDER BY seq").fetchall()]
            self.assertEqual(actions, ["initialize"] + ["rewrite"] * 5)


if __name__ == "__main__":
    unittest.main()
