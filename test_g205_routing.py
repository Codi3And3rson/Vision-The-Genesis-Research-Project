"""Native payload routing and certificate falsification checks."""

import copy
import json
import unittest

from g205_research import read
from g205_routing import audit_routing, run_routing, selected_pairs


class NativeRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials = read("g205_evidence.json")["trials"]
        cls.rows = read("g204_evidence.json")["rows"]
        cls.data = run_routing(cls.trials, cls.rows)

    def test_all_observed_pairs_replayed(self):
        result = audit_routing(self.data, self.trials, self.rows)
        self.assertEqual(result["selected_pairs"], 96)
        self.assertEqual(result["runs"], 768)
        self.assertEqual(result["steps"], 2976)
        self.assertEqual(result["gamma_pairs"], 52)
        self.assertEqual(result["delta_pairs"], 44)

    def test_original_payload_enters_native_receiver(self):
        for case in self.data["cases"]:
            active = case["cases"]["active"]
            self.assertFalse(active["meta"]["receiver_initially_ready"])
            for run in active["runs"]:
                route = run["routing"]
                self.assertTrue(route["original_payload_delivered"])
                self.assertEqual(route["receiver_partner"], active["meta"]["payload"])
                self.assertEqual(route["receiver_partner_species"], "epsilon")
                self.assertEqual(route["route_activation_event"], run["accepted_step"])
                self.assertLess(run["accepted_step"], route["receiver_event"])
                self.assertEqual(len(route["receiver_newborn_outputs"]), 2)
                self.assertTrue(all(o["species"] == "epsilon" and o["port"] == 0
                                    for o in route["receiver_newborn_outputs"]))

    def test_matched_passive_payload_never_consumes_receiver(self):
        for case in self.data["cases"]:
            for run in case["cases"]["passive"]["runs"]:
                self.assertIsNone(run["consumer_step"])
                self.assertEqual(run["status"], "normal")
            self.assertTrue(all(c["active_only_consumption"] and c["output_changed"]
                                for c in case["contrasts"]))

    def test_json_round_trip(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)

    def _corrupt(self):
        # A complete one-candidate subset keeps corruption tests small while
        # still applying the audit's full candidate-coverage requirement.
        trial_index = self.data["cases"][0]["trial_index"]
        trials = [self.trials[trial_index]]
        return trials, run_routing(trials, self.rows)

    def test_reject_altered_payload_identity(self):
        trials, data = self._corrupt()
        data["cases"][0]["cases"]["active"]["runs"][0]["routing"]["receiver_partner"] += 1
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)

    def test_reject_altered_activation_provenance(self):
        trials, data = self._corrupt()
        data["cases"][0]["cases"]["active"]["runs"][0]["routing"]["route_activation_event"] = -1
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)

    def test_reject_altered_output_observation(self):
        trials, data = self._corrupt()
        data["cases"][0]["cases"]["active"]["runs"][0]["routing"]["final_receiver_outputs"]["receiver_aux1"] = ["agent", "gamma", 0]
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)

    def test_reject_missing_candidate(self):
        trials, data = self._corrupt()
        data["cases"] = []
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)

    def test_reject_inflated_final_batch_boundary(self):
        trials, data = self._corrupt()
        run = data["cases"][0]["cases"]["active"]["runs"][0]
        run["rounds"][-1] += 1
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)

    def test_passive_payload_boundary_remains_labelled(self):
        for case in self.data["cases"]:
            meta = case["cases"]["passive"]["meta"]
            self.assertIn(["inactive_payload", meta["payload"], 1], meta["labels"])
        trials, data = self._corrupt()
        meta = data["cases"][0]["cases"]["passive"]["meta"]
        meta["labels"] = [label for label in meta["labels"] if label[0] != "inactive_payload"]
        with self.assertRaises(AssertionError):
            audit_routing(data, trials, self.rows)


if __name__ == "__main__":
    unittest.main()
