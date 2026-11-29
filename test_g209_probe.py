"""Focused tests of identical packets, readiness, and hidden support supply."""
import unittest

from genesis_kernel import Universe
from g209_probe import build, explore, first_counterexample


class IdenticalInputProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate = explore("gamma_dimer")
        cls.blocked = explore("blocked_dimer")
        cls.eraser = explore("epsilon_control")
        cls.repairs = [first_counterexample(n) for n in ("delta_dimer", "bare_delta")]

    def test_packets_have_identical_indexed_topology_and_roles(self):
        for name in ("gamma_dimer", "delta_dimer", "bare_delta", "epsilon_control"):
            _, roles = build(name)
            codes = roles["packet_codes"]
            self.assertEqual(codes[0], codes[1])
            self.assertEqual(codes[1], codes[2])
        code = self.candidate["roles"]["packet_codes"][0]
        self.assertEqual(code["species"], ["delta", "gamma"])
        self.assertEqual(code["internal_wires"], [[[0, 1], [1, 2]], [[0, 2], [1, 0]]])
        self.assertEqual(code["slots"], {"entry": [0, 0], "continuation": [1, 1]})

    def test_ready_core_reused_twice_under_every_dimer_schedule(self):
        paths = self.candidate["paths"]
        self.assertEqual(len(paths), 8)
        for p in paths:
            self.assertEqual(len(p["events"]), 9)
            self.assertTrue(p["all_enabled_inputs_core_ready"])
            self.assertTrue(p["inputs_consumed_in_order"])
            self.assertEqual(p["later_packets_observed"], [2, 3])
            self.assertTrue(p["all_inputs_consumed"])
            self.assertTrue(p["terminal"])
            self.assertIsNotNone(p["terminal_core_map"])
            self.assertEqual(p["ledger"]["final_agents"], 2)

    def test_whole_shape_reuses_untouched_helpers_and_fails_renewal(self):
        roles = self.candidate["roles"]
        for p in self.candidate["paths"]:
            self.assertFalse(p["all_later_whole_modules_without_reserve"])
            consumed = set()
            observed_later = 0
            for c in p["checkpoints"]:
                if c["after"]:
                    consumed.update(p["events"][c["after"] - 1]["consumed"])
                for r in c["enabled"]:
                    if r["packet"] == 1:
                        self.assertIsNotNone(r["whole_without_reserve_map"])
                        continue
                    observed_later += 1
                    helper = roles["helpers"][r["packet"] - 1]
                    self.assertIsNotNone(r["whole_shape_map"])
                    self.assertEqual(r["reserved_helpers_in_shape"], [helper])
                    self.assertNotIn(helper, consumed)
                    self.assertIsNone(r["whole_without_reserve_map"])
                    self.assertEqual(r["whole_module_agent_deficit_without_reserve"], 1)
            self.assertEqual(observed_later, 2)
            self.assertEqual(p["ledger"]["original_helpers_consumed"], roles["helpers"])

    def test_uniform_delta_helper_and_bare_tokens_have_short_counterexamples(self):
        for case, length in zip(self.repairs, (2, 1)):
            p = case["counterexample"]
            self.assertEqual(len(p["events"]), length)
            self.assertFalse(p["all_enabled_inputs_core_ready"])
            self.assertTrue(case["violations"])
            u = Universe.from_state(p["final"])
            for r in case["violations"]:
                self.assertIn(tuple(r["pair"]), u.active_pairs())
                d = case["roles"]["inputs"][r["packet"] - 1]
                partner = next(a for a in r["pair"] if a != d)
                self.assertFalse(u.agents[partner] == "gamma" and
                                 u.wires.get((partner, 1)) == (partner, 2))

    def test_blocking_first_input_prevents_later_release(self):
        self.assertEqual(len(self.blocked["paths"]), 1)
        p = self.blocked["paths"][0]
        self.assertFalse(p["events"])
        self.assertFalse(p["later_packets_observed"])
        self.assertFalse(p["all_inputs_consumed"])

    def test_epsilon_control_recognizes_atomic_one_agent_renewal(self):
        self.assertEqual(len(self.eraser["paths"]), 1)
        p = self.eraser["paths"][0]
        self.assertEqual(len(p["events"]), 3)
        self.assertTrue(p["all_enabled_inputs_core_ready"])
        self.assertTrue(p["inputs_consumed_in_order"])
        self.assertEqual(p["later_packets_observed"], [2, 3])
        self.assertIsNotNone(p["terminal_core_map"])
        self.assertTrue(p["all_inputs_consumed"])
        self.assertEqual([e["rule"] for e in p["events"]], ["delta-epsilon"] * 3)

    def test_every_retained_trace_replays_and_balances_material(self):
        records = [(case, p) for case in (self.candidate, self.blocked, self.eraser)
                   for p in case["paths"]]
        records += [(case, case["counterexample"]) for case in self.repairs]
        self.assertEqual(sum(len(p["events"]) for _, p in records), 78)
        for case, p in records:
            u = Universe.from_state(case["initial"])
            for event in p["events"]:
                self.assertIn(tuple(event["pair"]), u.active_pairs())
                before = set(u.agents)
                self.assertEqual(u.rewrite(*event["pair"]), event["rule"])
                self.assertEqual(sorted(set(u.agents) - before), event["born"])
                self.assertEqual(sorted(before - set(u.agents)), event["consumed"])
            self.assertEqual(u.state(), p["final"])
            ledger = p["ledger"]
            self.assertEqual(ledger["initial_agents"] + ledger["births"] - ledger["consumptions"], ledger["final_agents"])


if __name__ == "__main__":
    unittest.main()
