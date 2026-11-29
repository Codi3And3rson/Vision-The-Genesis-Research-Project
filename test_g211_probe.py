"""Focused checks for a causal gate and its incorrect native replacement."""
import unittest

from genesis_kernel import Universe
from g211_probe import build, commutation_counterexample, scan


class RenewingGateProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate = scan()
        cls.blocked = scan("blocked_gate")
        cls.repair = commutation_counterexample()

    def test_identical_packets_have_no_prepared_gamma_gate_bank(self):
        u, roles = build()
        self.assertEqual(len(u.agents), 14)
        functional_gammas = {a for a, s in u.agents.items() if s == "gamma"}
        functional_gammas -= set(roles["anchors"].values())
        self.assertEqual(functional_gammas, {roles["core"], roles["helper"], roles["gate"]})
        self.assertEqual(roles["packet_codes"][0], roles["packet_codes"][1])
        code = roles["packet_codes"][0]
        self.assertEqual(code["species"], ["delta"] * 4)
        self.assertEqual(code["internal_wires"],
                         [[[0, 2], [1, 0]], [[1, 1], [2, 0]], [[2, 1], [3, 0]]])
        self.assertEqual(set(code["slots"]),
                         {"core_in", "helper_in", "gate_signal", "core_out", "helper_out", "gate_out"})

    def test_all_first_release_paths_restore_loops_but_not_gate_topology(self):
        case = self.candidate
        self.assertEqual(case["visited_prefixes"], 1224)
        self.assertEqual(case["outcome_counts"], {
            "ready_roles_wrong_gate_clean": 336,
            "ready_roles_wrong_gate_with_residue": 42})
        self.assertEqual(case["path_lengths"], {9: 42, 10: 336})
        self.assertEqual(case["observation_counts"]["three_native_loops"], 378)
        self.assertEqual(case["observation_counts"]["original_gate_consumed"], 378)
        self.assertEqual(case["observation_counts"]["strict_native_gate_renewal"], 0)
        for path in case["representatives"].values():
            observed = path["checkpoints"][-1]["handoff"]
            self.assertTrue(observed["next_input_enabled"])
            self.assertTrue(all(observed["role_loops_ready"].values()))
            self.assertTrue(all(observed["role_newborn"].values()))
            self.assertTrue(observed["original_gate_consumed"])
            self.assertFalse(observed["gate_topology_ready"])
            self.assertIsNone(observed["whole_module_map"])

    def test_native_replacement_is_at_gate_signal_but_has_wrong_auxiliary_cuts(self):
        roles = self.candidate["roles"]
        nd, nt, _, nr = roles["packets"][1]
        self.assertEqual(len(roles["module_template"]["slots"]), 5)
        for path in self.candidate["representatives"].values():
            observed = path["checkpoints"][-1]["handoff"]
            replacement, port = observed["role_ports"]["gate_signal"]
            self.assertEqual(port, 0)
            u = Universe.from_state(path["final"])
            self.assertEqual(u.wires[(replacement, 0)], (nr, 1))
            self.assertEqual(observed["gate_candidate_auxiliary_wires"],
                             {"1": (replacement, 2), "2": (replacement, 1)})
            targets = observed["required_gate_auxiliary_targets"]
            self.assertEqual(targets["1"], (nt, 2))
            self.assertEqual(targets["2"], (roles["anchors"]["core_tail"], 1))
            self.assertNotEqual(targets["1"], targets["2"])
            self.assertNotIn((nd, 0), targets.values())
            self.assertNotEqual(observed["gate_candidate_auxiliary_wires"], targets)

    def test_gate_blocking_prevents_release_in_every_complete_path(self):
        case = self.blocked
        self.assertEqual(case["visited_prefixes"], 441)
        self.assertEqual(case["outcome_counts"], {"blocked": 112})
        self.assertEqual(case["path_lengths"], {9: 112})
        self.assertEqual(case["observation_counts"]["original_gate_consumed"], 0)
        path = case["representatives"]["blocked"]
        self.assertTrue(path["terminal"])
        self.assertFalse(path["checkpoints"][-1]["handoff"]["next_input_enabled"])
        self.assertIn(case["roles"]["gate"], dict(path["final"]["agents"]))
        self.assertEqual(path["ledger"], {"initial_agents": 16, "births": 16,
                                          "consumptions": 18, "final_agents": 14})

    def test_commutating_gate_exposes_unready_core_after_five_events(self):
        path = self.repair["path"]
        self.assertEqual(len(path["events"]), 5)
        self.assertEqual([e["rule"] for e in path["events"]], ["gamma-delta"] * 5)
        self.assertEqual(path["outcome"], "premature_release")
        observed = path["checkpoints"][-1]["handoff"]
        self.assertTrue(observed["next_input_enabled"])
        self.assertFalse(observed["role_loops_ready"]["core"])
        self.assertFalse(observed["strict_native_gate_renewal"])
        u = Universe.from_state(path["final"])
        self.assertIn(tuple(observed["pair"]), u.active_pairs())
        core, _ = observed["role_ports"]["core"]
        self.assertFalse(u.wires.get((core, 1)) == (core, 2))

    def test_future_packet_stays_untouched_through_every_retained_prefix(self):
        for case in (self.candidate, self.blocked):
            self.assertEqual(case["observation_counts"]["future_packet_untouched"],
                             sum(case["outcome_counts"].values()))
        paths = list(self.candidate["representatives"].values())
        paths += list(self.blocked["representatives"].values()) + [self.repair["path"]]
        for path in paths:
            self.assertTrue(all(c["handoff"]["future_packet_untouched"] for c in path["checkpoints"]))

    def test_all_retained_native_events_replay_and_balance_material(self):
        records = [(case, path) for case in (self.candidate, self.blocked)
                   for path in case["representatives"].values()]
        records.append((self.repair, self.repair["path"]))
        self.assertEqual(sum(len(path["events"]) for _, path in records), 33)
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
        clean = self.candidate["representatives"]["ready_roles_wrong_gate_clean"]
        self.assertEqual(clean["ledger"], {"initial_agents": 14, "births": 16,
                                           "consumptions": 20, "final_agents": 10})


if __name__ == "__main__":
    unittest.main()
