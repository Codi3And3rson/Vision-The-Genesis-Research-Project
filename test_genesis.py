"""Standard-library tests for the initial mathematical substrate."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from genesis_kernel import Universe, UniverseArchive, make_seed


class RewriteTests(unittest.TestCase):
    def pair(self, sa, sb):
        u = Universe()
        a = u.new_agent(sa)
        b = u.new_agent(sb)
        u.connect((a, 0), (b, 0))
        return u, a, b

    def test_six_rules(self):
        expected = {
            ("gamma", "gamma"): (0, "gamma-gamma"),
            ("delta", "delta"): (0, "delta-delta"),
            ("epsilon", "epsilon"): (0, "epsilon-epsilon"),
            ("gamma", "delta"): (4, "gamma-delta"),
            ("gamma", "epsilon"): (2, "gamma-epsilon"),
            ("delta", "epsilon"): (2, "delta-epsilon"),
        }
        for pair, (count, rule) in expected.items():
            with self.subTest(pair=pair):
                u, a, b = self.pair(*pair)
                self.assertEqual(u.rewrite(a, b), rule)
                self.assertEqual(len(u.agents), count)
                self.assertEqual(u.tick, 1)
                u.validate()

    def test_reverse_order(self):
        u, a, b = self.pair("delta", "gamma")
        self.assertEqual(u.rewrite(a, b), "gamma-delta")
        u.validate()

    def test_annihilation_connectivity(self):
        for s, expected in (("gamma", [(0, 3), (1, 2)]),
                            ("delta", [(0, 2), (1, 3)])):
            with self.subTest(symbol=s):
                u, a, b = self.pair(s, s)
                leaves = [u.new_agent("epsilon") for _ in range(4)]
                for old, leaf in zip(((a, 1), (a, 2), (b, 1), (b, 2)), leaves):
                    u.connect(old, (leaf, 0))
                u.rewrite(a, b)
                self.assertEqual(len(u.active_pairs()), 2)
                for i, j in expected:
                    self.assertEqual(u.wires[(leaves[i], 0)], (leaves[j], 0))
                u.validate()

    def test_gamma_delta_feedback_loop(self):
        u, a, b = self.pair("gamma", "delta")
        u.connect((a, 1), (a, 2))
        u.rewrite(a, b)
        self.assertTrue(any(u.agents[x] == u.agents[y] == "delta"
                            for x, y in u.active_pairs()))
        u.validate()

    def test_erasure_propagates(self):
        u = make_seed()
        count = 0
        while u.active_pairs():
            self.assertLess(count, 40)
            u.step()
            count += 1
        self.assertEqual(len(u.agents), 0)
        self.assertGreater(count, 1)

    def test_capacity_fuel(self):
        u, a, b = self.pair("gamma", "delta")
        u.capacity = 3
        with self.assertRaises(RuntimeError):
            u.rewrite(a, b)
        self.assertEqual(u.tick, 0)
        u.capacity = 10
        u.fuel = 0
        with self.assertRaises(RuntimeError):
            u.rewrite(a, b)
        self.assertEqual(u.tick, 0)

    def test_free_ports_and_restore(self):
        u, a, b = self.pair("gamma", "delta")
        u.rewrite(a, b)
        restored = Universe.from_state(json.loads(json.dumps(u.state())))
        self.assertEqual(u.state(), restored.state())


class ArchiveTests(unittest.TestCase):
    def test_transactional_persistence_and_full_replay(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "universe.db"
            with UniverseArchive(path) as db:
                db.initialize("world", make_seed())
                world = db.load("world")
                while event := world.step():
                    db.commit_step("world", world, event)
                result = db.verify("world")
                self.assertTrue(result["verified"])
                self.assertEqual(result["ticks"], world.tick)
            with UniverseArchive(path) as restored:
                self.assertEqual(restored.load("world").state(), world.state())
                self.assertTrue(restored.verify("world")["verified"])

    def test_tampering_detected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "universe.db"
            with UniverseArchive(path) as db:
                db.initialize("world", make_seed())
                db.db.execute("UPDATE events SET state_hash='tampered' WHERE seq=0")
                db.db.commit()
                with self.assertRaises(AssertionError):
                    db.verify("world")


    def test_rejects_forged_world_transition(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "universe.db"
            with UniverseArchive(path) as db:
                db.initialize("world", make_seed())
                world = db.load("world")
                action = world.step()
                extra = world.new_agent("epsilon")  # unauthorized change
                with self.assertRaises(ValueError):
                    db.commit_step("world", world, action)
                self.assertEqual(db.load("world").tick, 0)
                self.assertEqual(db.verify("world")["events"], 1)

    def test_independent_rewrite_order(self):
        u = Universe()
        a, b, c, d = [u.new_agent(x) for x in
                      ("gamma", "epsilon", "delta", "epsilon")]
        u.connect((a, 0), (b, 0))
        u.connect((c, 0), (d, 0))
        v = Universe.from_state(u.state())
        u.rewrite(a, b)
        u.rewrite(c, d)
        v.rewrite(c, d)
        v.rewrite(a, b)
        self.assertEqual(sorted(u.agents.values()), sorted(v.agents.values()))
        self.assertEqual(len(u.active_pairs()), len(v.active_pairs()))
        u.validate()
        v.validate()


if __name__ == "__main__":
    unittest.main()
