"""Complete native-edge coverage, admission histories, and safety/liveness."""
import json
from pathlib import Path
import unittest

from genesis_kernel import Universe, digest
from g212_explore import audit, build_variant, observe, run_all
from g212_internal_blocker import run as blocker_counterexample


class NativeSafetyLiveness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {tuple(c["summary"]["permutation"]): c for c in run_all()}

    def test_identical_packets_and_no_prepared_replacement_gates(self):
        for permutation, case in self.cases.items():
            graph = case["graph"]
            roles = graph["roles"]
            u = Universe.from_state(graph["initial"])
            self.assertEqual(roles["packet_codes"][0], roles["packet_codes"][1])
            self.assertEqual({a for a, kind in u.agents.items() if kind == "gamma"}
                             - set(roles["anchors"].values()), {1, 2, 3})
            for i, packet in enumerate(roles["packets"]):
                self.assertTrue(all(u.agents[a] == "delta" for a in packet))
                r, b = packet[3], packet[2]
                self.assertEqual(roles["entries"][i]["gate0"], (r, permutation[0]))
                self.assertEqual(u.wires[(r, permutation[1])], (b, 1))
                self.assertEqual(roles["exits"][i]["gate0"], (r, permutation[2]))

    def test_complete_graph_counts_and_no_resource_cutoff(self):
        expected = {(0, 1, 2): (4644, 15998, 8917778520, 22),
                    (0, 2, 1): (2943, 9427, 26280932, 16),
                    (1, 0, 2): (195, 538, 3667356, 22),
                    (1, 2, 0): (19, 32, 30, 7),
                    (2, 0, 1): (195, 538, 3667356, 22),
                    (2, 1, 0): (19, 32, 30, 7)}
        for permutation, case in self.cases.items():
            s = case["summary"]
            self.assertTrue(s["complete"])
            self.assertFalse(s["cutoffs"])
            self.assertEqual((s["states_discovered"], s["edges"], s["maximal_paths"], s["max_depth"]), expected[permutation])
            self.assertEqual(s["cycles"], 0)
            self.assertLessEqual(s["max_population"], 30)

    def test_safety_and_liveness_are_separate_and_never_both_hold(self):
        for permutation, case in self.cases.items():
            s = case["summary"]
            self.assertEqual(s["strict_safe_live_paths"], 0)
            if permutation[2] == 0:
                self.assertEqual(s["unsafe_maximal_paths"], 0)
                self.assertEqual(s["liveness"], "failed")
                self.assertEqual(s["first_ready_graph_states"], 0)
                self.assertIsNone(case["shortest_premature_prefix"])
            else:
                self.assertEqual(s["unsafe_maximal_paths"], s["maximal_paths"])
                self.assertIsNotNone(case["shortest_premature_prefix"])
        baseline = self.cases[(0, 1, 2)]["summary"]
        self.assertTrue(baseline["all_maximal_paths_terminal_module_ready"])
        self.assertTrue(baseline["renewal_then_subsequent_processing_possible"])
        self.assertEqual(sum(c["paths"] for c in baseline["terminal_classes"] if c["first_renewal_seen"]), 951105600)
        self.assertEqual(baseline["first_ready_graph_states"], 4)
        for p in ((1, 0, 2), (2, 0, 1)):
            row = self.cases[p]["summary"]["terminal_classes"][0]
            self.assertTrue(row["packets_consumed"])
            self.assertFalse(row["terminal_module_ready"])

    def test_archive_reconstructs_every_edge_and_omits_no_enabled_pair(self):
        # Independent traversal of the retained DAG: no scheduler or safety
        # filter may remove an enabled interaction, including a premature one.
        archive = json.loads(Path(__file__).with_name("g212_graphs.json").read_bytes())
        self.assertEqual({tuple(g["permutation"]) for g in archive["cases"]}, set(self.cases))
        for graph in archive["cases"]:
            permutation = tuple(graph["permutation"])
            self.assertTrue(graph["complete"])
            self.assertEqual(len(graph["nodes"]), self.cases[permutation]["summary"]["states_discovered"])
            roles, nodes = graph["roles"], graph["nodes"]
            original = {a for a, _ in graph["initial"]["agents"]}
            states = {0: Universe.from_state(graph["initial"])}
            for node in nodes:
                u = states[node["id"]]
                self.assertEqual(digest(u.state()), node["digest"])
                self.assertEqual(u.tick, node["depth"])
                self.assertEqual([tuple(e["pair"]) for e in node["edges"]], u.active_pairs())
                actual = observe(u, roles, original)
                for key, value in actual.items():
                    self.assertEqual(json.dumps(node[key], sort_keys=True), json.dumps(value, sort_keys=True))
                if permutation[2] == 0:
                    self.assertFalse(actual["future_active_pairs"])
                    fixed = {roles["gate"]} | {packet[3] for packet in roles["packets"]}
                    self.assertTrue(fixed <= set(u.agents))
                    self.assertFalse(any(set(pair) & fixed for pair in u.active_pairs()))
                for edge in node["edges"]:
                    child = Universe.from_state(u.state())
                    child.rewrite(*edge["pair"])
                    self.assertEqual(digest(child.state()), nodes[edge["to"]]["digest"])
                    self.assertEqual(nodes[edge["to"]]["depth"], node["depth"] + 1)
                    states.setdefault(edge["to"], child)
            self.assertEqual(len(states), len(nodes))

    def test_all_witnesses_replay_and_admission_is_not_rechecked_during_processing(self):
        saw_post_admission_change = False
        for case in self.cases.values():
            paths = [w["trace"] for w in case["terminal_witnesses"]]
            if case["shortest_premature_prefix"]:
                paths.append(case["shortest_premature_prefix"])
            for path in paths:
                u = Universe.from_state(case["graph"]["initial"])
                for event in path["events"]:
                    self.assertIn(tuple(event["pair"]), u.active_pairs())
                    before = set(u.agents)
                    self.assertEqual(u.rewrite(*event["pair"]), event["rule"])
                    self.assertEqual(sorted(set(u.agents) - before), event["born"])
                    self.assertEqual(sorted(before - set(u.agents)), event["consumed"])
                self.assertEqual(u.state(), path["final"])
                admitted = False
                for row in path["checkpoints"]:
                    admitted = admitted or row["first_ready"]
                    self.assertEqual(row["admitted"], admitted)
                    saw_post_admission_change |= admitted and not row["first_ready"] and bool(row["future_active_pairs"])
        self.assertTrue(saw_post_admission_change)

    def test_bounds_cannot_be_reported_as_proved_safety_or_liveness(self):
        for limits in ({"max_states": 1}, {"max_events": 0}):
            bounded = audit(**limits)
            self.assertFalse(bounded["summary"]["complete"])
            self.assertTrue(bounded["summary"]["cutoffs"])
            self.assertEqual(bounded["summary"]["safety"], "unresolved")
            self.assertEqual(bounded["summary"]["liveness"], "unresolved")

    def test_internal_blocker_counterexample_is_native_and_retained(self):
        c = blocker_counterexample()
        self.assertEqual(len(c["events"]), 2)
        u = Universe.from_state(c["initial"])
        for event in c["events"]:
            self.assertIn(tuple(event["pair"]), u.active_pairs())
            self.assertEqual(u.rewrite(*event["pair"]), "gamma-delta")
        self.assertEqual(u.state(), c["final"])
        self.assertEqual(c["future_active_pairs"], [[13, 27]])
        self.assertTrue(c["original_core_helper_untouched"])
        self.assertIn((13, 27), u.active_pairs())


if __name__ == "__main__":
    unittest.main()
