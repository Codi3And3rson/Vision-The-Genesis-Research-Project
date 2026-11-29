"""Behavioural and certificate corruption checks for G-205 finite controls."""

import json
import unittest

from g205_controls import audit_controls, build_control, control_certificate, run_controls, verify_control


class FiniteControls(unittest.TestCase):
    def test_sequential_native_consumer(self):
        c = control_certificate(4)
        self.assertEqual(len(c["trace"]), 5)
        self.assertEqual([e["causal_parent"] for e in c["events"]], [None, 1, 2, 3, 4])
        self.assertTrue(c["outcome"]["native_consumer_fired"])
        self.assertFalse(c["outcome"]["remaining_original_relays"])
        self.assertFalse(c["outcome"]["reusable_cycle_demonstrated"])
        self.assertEqual(verify_control(c)["causal_edges"], 4)

    def test_downstream_cannot_fire_early(self):
        u, labels = build_control(2)
        consumer = labels["consumer"]
        self.assertEqual(u.active_pairs(), [(labels["relays"][0], labels["stimulus"])])
        with self.assertRaises(ValueError):
            u.rewrite(consumer, labels["relays"][1])

    def test_passive_stimulus_is_quiescent(self):
        for depth in (1, 2, 4):
            c = control_certificate(depth, False)
            self.assertEqual(c["initial"], c["final"])
            self.assertEqual(c["trace"], [])
            self.assertFalse(c["outcome"]["native_consumer_fired"])
            verify_control(c)

    def test_json_round_trip_and_aggregate(self):
        data = json.loads(json.dumps(run_controls()))
        self.assertEqual(audit_controls(data), {
            "cases": 6, "steps": 10, "causal_edges": 7,
            "relay_events": 7, "consumer_events": 3, "passive_controls": 3,
        })

    def test_reject_corrupt_pair(self):
        c = control_certificate(2)
        c["trace"][0][0] = c["labels"]["consumer"]
        with self.assertRaises(AssertionError):
            verify_control(c)

    def test_reject_corrupt_causal_origin(self):
        c = control_certificate(2)
        c["events"][1]["causal_parent"] = None
        with self.assertRaises(AssertionError):
            verify_control(c)

    def test_reject_corrupt_output(self):
        c = control_certificate(2)
        c["events"][0]["emitted"][0]["recipient"] = [c["labels"]["consumer"], 0]
        with self.assertRaises(AssertionError):
            verify_control(c)

    def test_reject_reuse_claim(self):
        c = control_certificate(1)
        c["outcome"]["reusable_cycle_demonstrated"] = True
        with self.assertRaises(AssertionError):
            verify_control(c)


if __name__ == "__main__":
    unittest.main()
