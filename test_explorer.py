"""Independent tests for Seed 0.2, including a known bounded finite-horizon witness."""
import json
import tempfile
import unittest
from pathlib import Path

from genesis_kernel import ARITY, Universe, UniverseArchive
from genesis_explorer import (
    canonical_structure, evaluate, observed_period, random_net, save_witness
)


class ExplorerTests(unittest.TestCase):
    def test_seed_generation_reproducible(self):
        a = random_net(247, n_agents=6)
        b = random_net(247, n_agents=6)
        self.assertEqual(a.state(), b.state())
        self.assertGreater(len(a.active_pairs()), 0)

    def test_canonical_signature_ignores_agent_numbers(self):
        source = random_net(247, n_agents=6)
        other = Universe(capacity=256, fuel=500)
        rename = {node: node + 100 for node in source.agents}
        other.agents = {rename[node]: sym for node, sym in source.agents.items()}
        other.next_id = 200
        for a, b in source.wires.items():
            if a < b:
                other.connect((rename[a[0]], a[1]), (rename[b[0]], b[1]))
        self.assertEqual(canonical_structure(source), canonical_structure(other))

    def test_canonical_signature_separates_port_topologies(self):
        a = Universe()
        x, y = [a.new_agent('gamma') for _ in range(2)]
        a.connect((x, 0), (y, 0))
        a.connect((x, 1), (y, 1))
        b = Universe()
        x, y = [b.new_agent('gamma') for _ in range(2)]
        b.connect((x, 0), (y, 0))
        b.connect((x, 1), (y, 2))
        self.assertNotEqual(canonical_structure(a), canonical_structure(b))

    def test_tracked_limit(self):
        u = Universe(capacity=64)
        for _ in range(33):
            u.new_agent('epsilon')
        self.assertIsNone(canonical_structure(u))

    def test_finite_horizon_cycle_detector(self):
        trace = list('abcd' * 5)
        self.assertEqual(observed_period(trace), 4)
        self.assertIsNone(observed_period(list('abcdefgh')))
        self.assertIsNone(observed_period(['a'] * 10 + [None]))

    def test_bounded_activity_witness(self):
        candidate = random_net(247, n_agents=6, capacity=256, fuel=500)
        before = json.dumps(candidate.state(), sort_keys=True)
        r = evaluate(candidate, 150)
        self.assertEqual(json.dumps(candidate.state(), sort_keys=True), before)
        self.assertEqual(r['steps_executed'], 150)
        self.assertEqual(r['stop_reason'], 'step_limit')
        self.assertEqual(r['observed_suffix_period'], 4)
        self.assertGreater(r['final_active_pairs'], 0)
        self.assertLessEqual(r['max_agents'], 8)
        self.assertGreaterEqual(r['min_agents'], 4)

    def test_witness_archives_and_replays(self):
        candidate = random_net(247, n_agents=6, capacity=256, fuel=500)
        r = evaluate(candidate, 30)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'witness.sqlite'
            verified = save_witness(str(path), 'organization', candidate, r)
            self.assertTrue(verified['verified'])
            self.assertEqual(verified['ticks'], 30)
            with UniverseArchive(path) as archive:
                self.assertEqual(archive.verify('organization'), verified)


if __name__ == '__main__':
    unittest.main()
