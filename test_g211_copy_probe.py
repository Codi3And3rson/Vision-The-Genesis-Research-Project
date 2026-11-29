"""True three-port copying, exact module renewal, and premature packet entry."""
import unittest

from genesis_kernel import Universe
import g211_copy_probe


class FullGateCopyProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = g211_copy_probe.run()

    def test_identical_raw_packets_make_two_exact_native_gate_copies(self):
        case = self.case
        roles = case["roles"]
        u = Universe.from_state(case["initial"])
        self.assertEqual(roles["packet_codes"][0], roles["packet_codes"][1])
        self.assertEqual(roles["packet_codes"][0]["species"], ["delta"] * 6)
        self.assertEqual(len(roles["packet_codes"][0]["slots"]), 10)
        self.assertEqual({a for a, kind in u.agents.items() if kind == "gamma"} - set(roles["anchors"].values()), {1, 2, 3})
        for p in case["copy_witnesses"]:
            self.assertEqual(len(p["events"]), 3)
            end = p["checkpoints"][-1]["state"]
            self.assertTrue(end["both_gate_copies_native"])
            self.assertEqual(end["current_gate_copy_map"], {3: 23})
            self.assertEqual(end["next_gate_copy_map"], {3: 24})
            v = Universe.from_state(p["final"])
            # Independent indexed checks: the replacement has three distinct
            # external connections, not the failed one-port loop substitute.
            for port, role in enumerate(("gate0", "gate1", "gate2")):
                self.assertEqual(v.wires[(24, port)], roles["entries"][1][role])
            self.assertNotEqual(v.wires[(24, 1)], (24, 2))

    def test_future_gate_copy_entry_is_enabled_after_one_event(self):
        p = self.case["counterexample"]
        self.assertEqual(len(p["events"]), 1)
        end = p["checkpoints"][-1]["state"]
        self.assertEqual(end["future_packet_active_pairs"], [[13, 24]])
        self.assertFalse(end["main_header_enabled"])
        self.assertFalse(end["exact_native_module_return"])
        self.assertIsNone(end["next_gate_copy_map"])
        self.assertEqual(p["premature_future_entry_events"], [1])
        u = Universe.from_state(p["final"])
        self.assertIn((13, 24), u.active_pairs())
        u.rewrite(13, 24)
        self.assertNotIn(13, u.agents)
        self.assertIn(1, u.agents)
        self.assertIn(2, u.agents)

    def test_selected_cycle_restores_whole_module_without_protecting_all_entries(self):
        p = self.case["whole_return_witness"]
        self.assertEqual(len(p["events"]), 11)
        end = p["checkpoints"][-1]["state"]
        self.assertTrue(end["exact_native_module_return"])
        self.assertTrue(end["future_packet_untouched"])
        self.assertEqual(end["whole_module_map"], {1: 32, 2: 36, 3: 28})
        self.assertEqual([c["after"] for c in p["checkpoints"] if c["state"]["main_header_enabled"]], [11])
        self.assertEqual(p["premature_future_entry_events"], list(range(3, 11)))
        self.assertEqual(p["ledger"], {"initial_agents": 20, "births": 16, "consumptions": 22, "final_agents": 14})

    def test_every_copy_candidate_trace_replays_with_native_material_accounting(self):
        paths = self.case["copy_witnesses"] + [self.case["counterexample"], self.case["whole_return_witness"]]
        self.assertEqual(sum(len(p["events"]) for p in paths), 18)
        for p in paths:
            u = Universe.from_state(self.case["initial"])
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
