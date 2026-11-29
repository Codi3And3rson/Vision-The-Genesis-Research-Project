"""Focused checks for native helper production and release timing in G-210."""
import unittest

from genesis_kernel import Universe
from g210_probe import build, delayed_witness, explore


class NativeHelperProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.isolated = explore(1, stop_at_release=False)
        cls.release = explore(3)
        cls.disabled = explore(3, cut="helper")
        cls.blocked = explore(3, cut="input")
        cls.witness = delayed_witness()

    def test_identical_delta_packets_have_no_prepared_gamma_helper_bank(self):
        for n in (1, 3):
            u, roles = build(n)
            self.assertEqual(len(u.agents), 2 + 2 * n + 2)
            functional_gammas = {a for a, s in u.agents.items() if s == "gamma"}
            functional_gammas -= set(roles["anchors"].values())
            self.assertEqual(functional_gammas, {roles["core"], roles["helper"]})
            for packet in roles["packets"]:
                self.assertEqual([u.agents[a] for a in packet], ["delta", "delta"])
            code = roles["packet_codes"][0]
            self.assertTrue(all(c == code for c in roles["packet_codes"]))
            self.assertEqual(code["internal_wires"], [[[0, 2], [1, 0]]])
            self.assertEqual(code["slots"], {"core_in": [0, 0], "helper_in": [0, 1],
                                             "core_out": [1, 2], "helper_out": [1, 1]})

    def test_every_isolated_cycle_restores_both_roles_natively(self):
        case = self.isolated
        self.assertEqual(len(case["paths"]), 8)
        original = {a for a, _ in case["initial"]["agents"]}
        for path in case["paths"]:
            self.assertEqual(len(path["events"]), 5)
            self.assertTrue(path["terminal"])
            self.assertTrue(path["original_helper_consumed"])
            boundary = path["final_boundary"]
            self.assertTrue(boundary["restored_native_module"])
            self.assertTrue(boundary["exact_agent_partition"])
            self.assertTrue(all(boundary["role_loop_ready"].values()))
            self.assertTrue(all(boundary["role_newborn"].values()))
            self.assertFalse(set(boundary["module_map"].values()) & original)
            self.assertEqual(path["ledger"], {"initial_agents": 6, "births": 8,
                                              "consumptions": 10, "final_agents": 4})

    def test_every_first_release_prefix_has_newborn_but_unready_roles(self):
        paths = self.release["paths"]
        self.assertEqual(len(paths), 5)
        self.assertEqual(sorted(len(p["events"]) for p in paths), [2, 3, 3, 4, 4])
        for path in paths:
            self.assertEqual(path["stopped_at"], "first_later_input_enabled")
            self.assertFalse(path["terminal"])
            self.assertEqual(len(path["later_enabled_states"]), 1)
            row = path["later_enabled_states"][0]
            self.assertEqual(row["packet"], 2)
            self.assertTrue(all(row["role_newborn"].values()))
            self.assertFalse(any(row["role_loop_ready"].values()))
            self.assertIsNone(row["module_map"])
            self.assertFalse(row["restored_native_module"])
            self.assertEqual(path["premature_enabled_states"], [row])

    def test_helper_disabled_still_releases_next_input(self):
        case = self.disabled
        self.assertEqual(len(case["paths"]), 2)
        self.assertEqual(sorted(len(p["events"]) for p in case["paths"]), [2, 3])
        helper = case["roles"]["helper"]
        for path in case["paths"]:
            self.assertEqual(path["stopped_at"], "first_later_input_enabled")
            self.assertTrue(path["premature_enabled_states"])
            self.assertFalse(path["original_helper_consumed"])
            self.assertIn(helper, dict(path["final"]["agents"]))
            self.assertFalse(any(helper in e["consumed"] for e in path["events"]))

    def test_blocked_first_input_has_no_native_activity(self):
        self.assertEqual(len(self.blocked["paths"]), 1)
        path = self.blocked["paths"][0]
        self.assertEqual(path["events"], [])
        self.assertTrue(path["terminal"])
        self.assertEqual(path["later_enabled_states"], [])
        self.assertEqual(path["restored_boundaries"], [])

    def test_delayed_witness_renews_roles_but_does_not_protect_readiness(self):
        path = self.witness["path"]
        self.assertEqual(len(path["events"]), 15)
        self.assertEqual([r["after"] for r in path["restored_boundaries"]], [5, 10, 15])
        self.assertEqual([r["after"] for r in path["premature_enabled_states"]], [4, 9])
        self.assertEqual([r["module_map"] for r in path["restored_boundaries"]],
                         [{1: 18, 2: 17}, {1: 26, 2: 25}, {1: 34, 2: 33}])
        self.assertTrue(path["terminal"])
        self.assertTrue(path["final_boundary"]["restored_native_module"])
        self.assertEqual(path["ledger"], {"initial_agents": 10, "births": 24,
                                          "consumptions": 30, "final_agents": 4})

    def test_all_retained_native_events_replay_and_balance_material(self):
        records = [(case, path) for case in (self.isolated, self.release, self.disabled, self.blocked)
                   for path in case["paths"]]
        records.append((self.witness, self.witness["path"]))
        self.assertEqual(sum(len(path["events"]) for _, path in records), 76)
        for case, path in records:
            u = Universe.from_state(case["initial"])
            for event in path["events"]:
                self.assertIn(tuple(event["pair"]), u.active_pairs())
                before = set(u.agents)
                self.assertEqual(u.rewrite(*event["pair"]), event["rule"])
                self.assertEqual(sorted(set(u.agents) - before), event["born"])
                self.assertEqual(sorted(before - set(u.agents)), event["consumed"])
            self.assertEqual(u.state(), path["final"])
            ledger = path["ledger"]
            self.assertEqual(ledger["initial_agents"] + ledger["births"] - ledger["consumptions"],
                             ledger["final_agents"])


if __name__ == "__main__":
    unittest.main()
