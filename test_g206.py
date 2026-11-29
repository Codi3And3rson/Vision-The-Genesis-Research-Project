"""Native two-input ordering, provenance, bounds, and certificate falsification."""
import copy
import unittest

from g205_research import read
from g206_audit import audit, verify_run
from g206_research import execute_two


class G206(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = read("g206_evidence.json")
        cls.positive = next(p for p in cls.z["placements"]
                            if p["contrasts"]["epsilon"][0]["sequential_response"])
        cls.case = cls.positive["cases"]["epsilon"]
        cls.baseline_run = cls.case["runs"][0]

    def replay(self, run, limits=None):
        return verify_run(self.baseline_run["initial"], self.case["meta"], run,
                          self.z["limits"] if limits is None else limits)

    def test_complete_independent_replay(self):
        actual = audit(self.z, write=False)
        self.assertEqual(actual, read("g206_audit.json"))
        self.assertEqual(actual["stats"]["placements"], 524)
        self.assertEqual(actual["stats"]["replayed_runs"], 10480)
        self.assertEqual(sum(actual["by_mode"][k]["sequential_contacts_all_policies"]
                             for k in ("epsilon", "gamma", "delta")), 984)
        self.assertEqual(sum(actual["by_mode"][k]["sequential_responses_all_policies"]
                             for k in ("epsilon", "gamma", "delta")), 320)

    def test_first_gate_second_order_is_native(self):
        for run in self.case["runs"]:
            self.assertLess(run["first_step"], run["gate_step"])
            self.assertLess(run["gate_step"], run["second_step"])
            self.assertLessEqual(run["gate_step"], run["second_ready_step"])
            self.assertTrue(run["second_partner"]["module_ancestors"])
            self.assertFalse(self.case["meta"]["initial_second_ready"])

    def test_blocking_first_prevents_second_release(self):
        blocked = self.positive["cases"]["first_off"]
        for run in blocked["runs"]:
            self.assertIsNone(run["first_step"])
            self.assertIsNone(run["gate_step"])
            self.assertIsNone(run["second_step"])
            self.assertFalse(run["acknowledged"])

    def test_passive_second_preserves_first_acknowledgement(self):
        passive = self.positive["cases"]["passive"]
        for run in passive["runs"]:
            self.assertTrue(run["acknowledged"])
            self.assertIsNone(run["second_step"])
        self.assertTrue(all(c["changed_spectators"] for c in self.positive["contrasts"]["epsilon"]))

    def test_reject_trace_and_batch_corruption(self):
        for mutation in ("pair", "inflated_end", "omitted_batch"):
            run = copy.deepcopy(self.baseline_run)
            if mutation == "pair":
                run["trace"][0] = [999999, 999998]
            elif mutation == "inflated_end":
                run["rounds"][-1] += 1
            else:
                run["rounds"].pop()
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_premature_second_and_false_gate(self):
        for key in ("first_step", "gate_step", "second_step", "second_ready_step"):
            run = copy.deepcopy(self.baseline_run)
            run[key] = -1
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_scaffold_as_module_partner(self):
        for key, value in (("module_ancestors", []), ("agent", self.case["meta"]["gate"][0]),
                           ("species", "invalid"), ("original_module_agent", False)):
            run = copy.deepcopy(self.baseline_run)
            run["second_partner"][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_corrupt_birth_provenance(self):
        run = copy.deepcopy(self.baseline_run)
        run["events"][0]["module_ancestors"] = []
        with self.assertRaises(AssertionError):
            self.replay(run)

    def test_reject_shape_and_output_fabrication(self):
        for key, value in (("original_open_shape_final", True), ("observation", {}),
                           ("endpoint", []), ("module_lineage_final", [-1]), ("acknowledged", False)):
            run = copy.deepcopy(self.baseline_run)
            run[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_modified_preparation_and_terminal_state(self):
        for key in ("initial", "final"):
            run = copy.deepcopy(self.baseline_run)
            run[key]["tick"] += 1
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_missing_or_duplicated_placement(self):
        for placements in (self.z["placements"][:-1], self.z["placements"] + self.z["placements"][:1]):
            bad = dict(self.z)
            bad["placements"] = placements
            with self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_changed_settings_or_provenance(self):
        for key, value in (("schema", "other"), ("policies", ["batch"]),
                           ("limits", {"steps": 257, "population": 160}), ("modes", ["epsilon"]),
                           ("hashes", {name: "0" * 64 for name in self.z["hashes"]})):
            bad = dict(self.z)
            bad[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_contrast_or_label_mutations(self):
        for mutation in ("contrast", "labels", "mode_missing"):
            bad = dict(self.z)
            bad["placements"] = list(self.z["placements"])
            bad["placements"][0] = copy.deepcopy(self.z["placements"][0])
            p = bad["placements"][0]
            if mutation == "contrast":
                p["contrasts"]["epsilon"][0]["sequential_response"] = not p["contrasts"]["epsilon"][0]["sequential_response"]
            elif mutation == "labels":
                p["cases"]["epsilon"]["meta"]["labels"].pop()
            else:
                del p["cases"]["first_off"]
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_exact_limit_normalization_and_real_caps(self):
        limits = {"steps": len(self.baseline_run["trace"]), "population": 160}
        result = execute_two(self.baseline_run["initial"], self.case["meta"], "batch", limits)
        self.assertEqual(result["status"], "normal")
        self.replay(result, limits)
        for limits, status in (({"steps": 0, "population": 160}, "step_cap"),
                               ({"steps": 256, "population": 1}, "population_cap")):
            result = execute_two(self.baseline_run["initial"], self.case["meta"], "batch", limits)
            self.assertEqual(result["status"], status)
            self.replay(result, limits)
            result["status"] = "normal"
            with self.assertRaises(AssertionError):
                self.replay(result, limits)


if __name__ == "__main__":
    unittest.main()
