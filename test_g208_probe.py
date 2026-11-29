"""Focused checks for the small G-208 readiness/support hypothesis probe."""
import unittest

from genesis_kernel import Universe
from g208_probe import explore, recycling_counterexample


class ReadinessProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {name: explore(name) for name in ("ungated", "single_ready_gate", "blocked_ready_gate")}

    def test_one_gate_protects_enabledness_but_is_consumed(self):
        case = self.cases["single_ready_gate"]
        self.assertEqual(len(case["paths"]), 2)
        for path in case["paths"]:
            self.assertEqual(len(path["trace"]), 6)
            self.assertTrue(path["all_second_enabled_states_core_ready"])
            self.assertTrue(path["second_selected_core_ready"])
            self.assertLess(path["gate_step"], path["second_step"])
            first_ready = path["second_enabled_observations"][0]
            self.assertEqual(first_ready["after"], path["gate_step"] + 1)
            self.assertEqual(first_ready["full_module_agent_deficit"], 3)
            self.assertFalse(first_ready["original_support_alive"])
            self.assertEqual(path["ledger"]["final_full_module_agent_deficit"], 2)

    def test_direct_continuation_has_a_premature_enabled_state(self):
        case = self.cases["ungated"]
        self.assertEqual(len(case["paths"]), 2)
        for path in case["paths"]:
            self.assertEqual(path["second_enabled_observations"][0]["after"], 1)
            self.assertFalse(path["second_enabled_observations"][0]["core_loop_ready"])
            self.assertFalse(path["all_second_enabled_states_core_ready"])
        self.assertEqual(sum(p["second_selected_core_ready"] for p in case["paths"]), 1)

    def test_blocked_first_cannot_release_second(self):
        paths = self.cases["blocked_ready_gate"]["paths"]
        self.assertEqual(len(paths), 1)
        self.assertFalse(paths[0]["trace"])
        self.assertIsNone(paths[0]["second_step"])
        self.assertFalse(paths[0]["first_acknowledged"])

    def test_all_retained_traces_replay_and_balance_material(self):
        for case in self.cases.values():
            for path in case["paths"]:
                u = Universe.from_state(case["initial"])
                for pair, event in zip(path["trace"], path["events"]):
                    self.assertIn(tuple(pair), u.active_pairs())
                    before = set(u.agents)
                    self.assertEqual(u.rewrite(*pair), event["rule"])
                    self.assertEqual(sorted(set(u.agents) - before), event["born"])
                    self.assertEqual(sorted(before - set(u.agents)), event["consumed"])
                self.assertEqual(u.state(), path["final"])
                ledger = path["ledger"]
                self.assertEqual(ledger["initial_agents"] + ledger["births"] - ledger["consumptions"], ledger["final_agents"])

    def test_recycling_gate_enables_unrestored_successor(self):
        cert = recycling_counterexample()
        self.assertEqual(len(cert["events"]), 4)
        self.assertEqual(cert["events"][-1]["rule"], "gamma-delta")
        self.assertFalse(cert["second_enabled_observation"]["core_loop_ready"])
        self.assertFalse(cert["full_module_restoration_certified"])
        u = Universe.from_state(cert["initial"])
        for event in cert["events"]:
            self.assertIn(tuple(event["pair"]), u.active_pairs())
            self.assertEqual(u.rewrite(*event["pair"]), event["rule"])
        self.assertEqual(u.state(), cert["state"])
        self.assertIn(tuple(cert["second_enabled_observation"]["pair"]), u.active_pairs())


if __name__ == "__main__":
    unittest.main()
