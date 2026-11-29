"""Focused native-graph, counterexample, and quotient checks for G-213."""
import hashlib
import json
from collections import Counter
from pathlib import Path
import random
import unittest

from genesis_kernel import Universe, digest
from g209_probe import KERNEL_HASH, native_event, closed
from g213_topology import build, observe, replay
from g213_explore import canonical, audit

ROOT = Path(__file__).resolve().parent


class G213Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = json.loads((ROOT / "g213_graph.json").read_text())
        cls.evidence = json.loads((ROOT / "g213_evidence.json").read_text())
        cls.representatives = []
        for node in cls.graph["nodes"]:
            parent = node["parent"]
            if parent is None:
                u = Universe.from_state(cls.graph["initial"])
            else:
                u = Universe.from_state(cls.representatives[parent["from"]].state())
                native_event(u, parent["pair"])
            cls.representatives.append(u)

    def test_kernel_and_identical_inputs(self):
        self.assertEqual(hashlib.sha256((ROOT / "genesis_kernel.py").read_bytes()).hexdigest(), KERNEL_HASH)
        u, roles = build()
        self.assertEqual(u.state(), self.graph["initial"])
        self.assertEqual(roles["packet_codes"][0], roles["packet_codes"][1])
        self.assertEqual(len(roles["module"]), 5)
        self.assertEqual(len(roles["anchors"]), 7)
        self.assertTrue(all(u.agents[a] == "delta" for packet in roles["packets"] for a in packet))
        self.assertEqual(u.active_pairs(), [(1, 6), (3, 9)])
        closed(u)

    def test_every_native_edge_and_quotient_bijection(self):
        graph = self.graph
        self.assertTrue(graph["complete"])
        self.assertFalse(graph["unexpanded_states"])
        limit = graph["initial"]["next_id"] - 1
        edge_count = 0
        for node, u in zip(graph["nodes"], self.representatives):
            self.assertEqual(digest(u.state()), node["digest"])
            observation = json.loads(json.dumps(observe(u, graph["roles"])))
            self.assertEqual(observation, {k: node[k] for k in observation})
            self.assertEqual([list(p) for p in u.active_pairs()], [e["pair"] for e in node["edges"]])
            self.assertGreater(u.fuel, 0)
            for edge in node["edges"]:
                v = Universe.from_state(u.state())
                native_event(v, edge["pair"])
                target = self.representatives[edge["to"]]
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
                edge_count += 1
        self.assertEqual(edge_count, 9669)

    def test_path_counts_by_independent_forward_propagation(self):
        nodes = self.graph["nodes"]
        for interface_only in (False, True):
            counts = [Counter() for _ in nodes]
            counts[0][(False, False)] = 1
            terminal = Counter()
            for n in sorted(nodes, key=lambda n: n["depth"]):
                b = n["boundaries"][0]
                ready = b["map"] is not None and b["tail_intact"] if interface_only else b["exact"]
                for (admitted, unsafe), count in counts[n["id"]].items():
                    admitted |= ready
                    unsafe |= bool(b["active_tail_pairs"]) and not admitted
                    if n["terminal"]:
                        self.assertTrue(n["terminal_ready"] and n["packets_consumed"])
                        self.assertEqual(n["depth"], 32)
                        terminal[admitted, unsafe] += count
                    for e in n["edges"]:
                        counts[e["to"]][admitted, unsafe] += count
            self.assertEqual(sum(terminal.values()), 31257645525443520)
            if interface_only:
                self.assertEqual(sum(v for (_, bad), v in terminal.items() if bad), 19803267169513920)
            else:
                expected = {(bool(c["admitted_mask"]), c["unsafe"]): c["paths"]
                            for c in self.evidence["summary"]["terminal_classes"]}
                self.assertEqual(dict(terminal), expected)

    def test_witnesses_and_both_shortest_entry_counterexamples(self):
        records = [w["trace"] for w in self.evidence["witnesses"]]
        records += [self.evidence["shortest_counterexample"]["trace"]]
        records += list(self.evidence["entry_counterexamples"].values())
        for saved in records:
            actual = replay(self.graph["initial"], self.graph["roles"], [e["pair"] for e in saved["events"]])
            self.assertEqual(json.loads(json.dumps(actual)), saved)
            ledger = saved["ledger"]
            self.assertEqual(ledger["initial_agents"] + ledger["births"] - ledger["consumptions"], ledger["final_agents"])
        for name, record in self.evidence["entry_counterexamples"].items():
            self.assertEqual(len(record["events"]), 13)
            b = record["checkpoints"][-1]["boundaries"][0]
            self.assertIsNone(b["map"])
            self.assertTrue(b["tail_intact"])
            a = self.graph["roles"]["entries"][1][name][0]
            self.assertTrue(any(a in p for p in b["active_tail_pairs"]))
        self.assertFalse(any(n["boundaries"][0]["active_tail_pairs"] for n in self.graph["nodes"] if n["depth"] < 13))
        safe = next(w["trace"] for w in self.evidence["witnesses"] if not w["classification"]["unsafe"])
        self.assertEqual([c["after"] for c in safe["checkpoints"] if any(b["exact"] for b in c["boundaries"])], [16, 32])
        self.assertTrue(all(c["boundaries"][0]["original_module_gone"] for c in safe["checkpoints"] if c["boundaries"][0]["exact"]))

    def test_fresh_id_renaming_including_detached_components(self):
        limit = self.graph["initial"]["next_id"] - 1
        rng = random.Random(213)
        for u in self.representatives[::37]:
            fresh = sorted(a for a in u.agents if a > limit)
            permuted = fresh[:]
            rng.shuffle(permuted)
            m = dict(zip(fresh, permuted))
            state = u.state()
            state["agents"] = [[m.get(a, a), s] for a, s in state["agents"]]
            state["wires"] = [[[m.get(a, a), p], [m.get(b, b), q]] for (a, p), (b, q) in state["wires"]]
            v = Universe.from_state(state)
            self.assertEqual(canonical(u, limit)[0], canonical(v, limit)[0])
        # Fixed original identities cannot be silently permuted.
        state = self.graph["initial"].copy()
        m = {1: 2, 2: 1}
        state["wires"] = [[[m.get(a, a), p], [m.get(b, b), q]] for (a, p), (b, q) in state["wires"]]
        self.assertNotEqual(canonical(Universe.from_state(state), limit)[0], canonical(self.representatives[0], limit)[0])

    def test_cutoff_is_not_reported_as_complete(self):
        result = audit(max_states=1)
        self.assertFalse(result["summary"]["complete"])
        self.assertEqual(result["summary"]["cutoffs"][0]["reason"], "state_bound")
        self.assertNotIn("maximal_paths", result["summary"])


if __name__ == "__main__":
    unittest.main()
