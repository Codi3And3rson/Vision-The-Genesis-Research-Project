"""Focused verification of G-214 convergence and its exact failure boundary."""
import hashlib
import json
from collections import Counter
from pathlib import Path
import unittest

from genesis_kernel import Universe, digest
from g209_probe import KERNEL_HASH, native_event
from g213_topology import observe, replay, build as baseline_build
from g213_explore import canonical
from g214_integrated import build
from g214_probe import residual_convergence

ROOT = Path(__file__).resolve().parent


class G214Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = json.loads((ROOT / "g214_graphs.json").read_text())
        cls.evidence = json.loads((ROOT / "g214_evidence.json").read_text())
        cls.states = {}
        for name, graph in cls.graphs.items():
            states = []
            for node in graph["nodes"]:
                parent = node["parent"]
                u = Universe.from_state(graph["initial"] if parent is None else states[parent["from"]].state())
                if parent is not None:
                    native_event(u, parent["pair"])
                states.append(u)
            cls.states[name] = states

    def test_unchanged_kernel_and_predecessor_artifacts(self):
        self.assertEqual(hashlib.sha256((ROOT / "genesis_kernel.py").read_bytes()).hexdigest(), KERNEL_HASH)
        for name, expected in json.loads((ROOT / "g213_validation.json").read_text())["artifact_sha256"].items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected, name)
        import g213_explore
        self.assertIs(g213_explore.build, baseline_build)

    def test_integrated_module_identical_inputs_and_resources(self):
        u, roles = build()
        self.assertEqual(u.state(), self.graphs["integrated"]["initial"])
        self.assertEqual(len(roles["module"]), 5)
        self.assertEqual(len(u.agents), 28)
        self.assertEqual(roles["packet_codes"][0], roles["packet_codes"][1])
        self.assertTrue(all(u.agents[a] == "delta" for packet in roles["packets"] for a in packet))
        self.assertEqual(u.active_pairs(), [(1, 6), (2, 8)])
        for name, graph in self.graphs.items():
            for node, state in zip(graph["nodes"], self.states[name]):
                self.assertLessEqual(len(state.agents), 40)
                self.assertGreater(state.fuel, 0)

    def test_all_native_edges_and_explicit_quotient_bijections(self):
        edges = 0
        for name, graph in self.graphs.items():
            self.assertTrue(graph["complete"])
            self.assertFalse(graph["unexpanded_states"])
            limit = graph["initial"]["next_id"] - 1
            for node, u in zip(graph["nodes"], self.states[name]):
                self.assertEqual(digest(u.state()), node["digest"])
                o = json.loads(json.dumps(observe(u, graph["roles"])))
                self.assertEqual(o, {k: node[k] for k in o})
                self.assertEqual([list(p) for p in u.active_pairs()], [e["pair"] for e in node["edges"]])
                for e in node["edges"]:
                    v = Universe.from_state(u.state())
                    native_event(v, e["pair"])
                    target = self.states[name][e["to"]]
                    ka, oa = canonical(v, limit)
                    kb, ob = canonical(target, limit)
                    self.assertEqual(ka, kb)
                    m = dict(zip(oa, ob))
                    self.assertEqual(set(m), set(v.agents))
                    self.assertEqual(set(m.values()), set(target.agents))
                    self.assertTrue(all(m[a] == a for a in m if a <= limit))
                    self.assertTrue(all(v.agents[a] == target.agents[b] for a, b in m.items()))
                    self.assertEqual({((m[a], p), (m[b], q)) for (a, p), (b, q) in v.wires.items()}, set(target.wires.items()))
                    self.assertEqual(target.tick, u.tick + 1)
                    edges += 1
        self.assertEqual(edges, 6747)

    def test_independent_path_count_and_terminal_contract(self):
        for name, graph in self.graphs.items():
            counts = [Counter() for _ in graph["nodes"]]
            counts[0][False, False] = 1
            terminal = Counter()
            for node in sorted(graph["nodes"], key=lambda n: n["depth"]):
                b = node["boundaries"][0]
                for (admitted, unsafe), n in counts[node["id"]].items():
                    admitted |= b["exact"]
                    unsafe |= bool(b["active_tail_pairs"]) and not admitted
                    if node["terminal"]:
                        terminal[admitted, unsafe, node["terminal_ready"], node["depth"]] += n
                    for e in node["edges"]:
                        counts[e["to"]][admitted, unsafe] += n
            expected = {(bool(c["admitted_mask"]), c["unsafe"], c["terminal_ready"], c["events"]): c["paths"]
                        for c in self.evidence["experiments"][name]["summary"]["terminal_classes"]}
            self.assertEqual(dict(terminal), expected)
            if name == "integrated":
                self.assertTrue(all(ready and depth == 32 for (_, _, ready, depth) in terminal))
            else:
                self.assertTrue(all(not ready and depth == 12 for (_, _, ready, depth) in terminal))

    def test_counterexamples_native_ledgers_and_frozen_cycles(self):
        for name, result in self.evidence["experiments"].items():
            graph = self.graphs[name]
            records = [w["trace"] for w in result["witnesses"]] + list(result["entry_counterexamples"].values())
            if "shortest_counterexample" in result:
                records.append(result["shortest_counterexample"]["trace"])
            for record in records:
                actual = replay(graph["initial"], graph["roles"], [e["pair"] for e in record["events"]])
                self.assertEqual(json.loads(json.dumps(actual)), record)
                ledger = record["ledger"]
                self.assertEqual(ledger["initial_agents"] + ledger["births"] - ledger["consumptions"], ledger["final_agents"])
        for record in self.evidence["experiments"]["integrated"]["entry_counterexamples"].values():
            self.assertEqual(len(record["events"]), 14)
            self.assertIsNone(record["checkpoints"][-1]["boundaries"][0]["map"])
            self.assertEqual(record["ledger"], {"initial_agents": 28, "births": 24, "consumptions": 28, "final_agents": 24})
        self.assertFalse(any(n["boundaries"][0]["active_tail_pairs"] for n in self.graphs["integrated"]["nodes"] if n["depth"] < 14))
        local = self.evidence["local_obstructions"]
        initial, roles = baseline_build()
        for record in (local["detached_cleanup"]["trace"], local["cleanup_only_counterexample"]):
            actual = replay(initial.state(), roles, [e["pair"] for e in record["events"]])
            self.assertEqual(json.loads(json.dumps(actual)), record)
        isolated = Universe.from_state(local["detached_cleanup"]["trace"]["final"])
        component = set(local["detached_cleanup"]["agents"])
        self.assertTrue(all(b in component for (a, _), (b, _) in isolated.wires.items() if a in component))
        for mode, row in local["frozen_auxiliary_cycles"].items():
            graph = self.graphs["coupled_" + mode]
            actual = replay(graph["initial"], graph["roles"], [e["pair"] for e in row["trace"]["events"]])
            self.assertEqual(json.loads(json.dumps(actual)), row["trace"])
            u = Universe.from_state(row["trace"]["final"])
            frozen = set(map(int, row["principals"]))
            self.assertTrue(all(u.wires[(a, 0)][0] in frozen and u.wires[(a, 0)][1] > 0 for a in frozen))

    def test_complete_residual_dependency_table(self):
        actual = residual_convergence(self.graphs["integrated"])
        self.assertEqual(json.loads(json.dumps(actual)), self.evidence["residual_convergence"])
        rows = actual["rows"]
        self.assertEqual(len(rows), 16)
        self.assertEqual(len(actual["unsafe_intact_frontier_nodes"]), 6)
        self.assertEqual(sum(row["exact_boundary"] for row in rows), 1)
        self.assertEqual(len(actual["base_witness"]["events"]), 12)
        base = Universe.from_state(actual["base_witness"]["final"])
        self.assertEqual(len(base.active_pairs()), 4)


if __name__ == "__main__":
    unittest.main()
