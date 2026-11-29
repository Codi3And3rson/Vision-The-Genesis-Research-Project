"""G-207 same-interface restoration, ledger and falsified-certificate checks."""
import copy
import unittest
from unittest.mock import patch

from genesis_kernel import Universe
from g205_research import read
from g207_audit import audit, checked_map, verify_run
from g207_research import execute


class G207(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = read("g207_evidence.json")
        cls.control = next(c for c in cls.z["loop_controls"] if c["kind"] == "delta" and not c["blocked"] and c["arm"] == 1)
        cls.positive = next(r for r in cls.control["runs"] if r["policy"] == "max")

    def replay(self, run, limits=None):
        return verify_run(self.positive["initial"], self.control["meta"], run,
                          self.z["limits"] if limits is None else limits)

    def test_complete_independent_replay(self):
        result = audit(self.z, write=False)
        self.assertEqual(result, read("g207_audit.json"))
        self.assertEqual(result["stats"]["contexts"], 3008)
        self.assertEqual(result["stats"]["main_runs"], 12032)
        for stage in ("raw", "normalized"):
            self.assertEqual(result["by_stage"][stage]["same_interface_reuse_runs"], 0)
            self.assertEqual(result["by_stage"][stage]["restoration_snapshot_runs"], 0)
        self.assertEqual(result["loop_controls"]["same_interface_reuse_runs"], 4)

    def test_loop_restores_with_native_output_and_no_reserve(self):
        r = self.positive
        self.assertTrue(r["same_interface_reuse"])
        self.assertTrue(r["before_second"]["full_turnover"])
        self.assertTrue(r["final_restoration"]["full_turnover"])
        self.assertFalse(r["unused_originals_spent_after_second"])
        self.assertFalse(r["prepared_support_consumed"])
        for record in (r["before_second"], r["final_restoration"]):
            self.assertTrue(record["outputs_native_and_separate"])
            self.assertFalse(record["unaccounted_agents"])

    def test_selected_restoration_does_not_hide_premature_enabledness(self):
        self.assertFalse(self.positive["causally_ready_reuse"])
        self.assertTrue(self.positive["premature_second_enabled_after"])
        for control in self.z["loop_controls"]:
            if control["kind"] == "delta" and not control["blocked"]:
                self.assertEqual([r["policy"] for r in control["runs"] if r["same_interface_reuse"]], ["reverse", "max"])
                self.assertTrue(all(not r["causally_ready_reuse"] for r in control["runs"]))

    def test_blocked_input_is_a_negative_control(self):
        for c in self.z["loop_controls"]:
            if c["blocked"]:
                for run in c["runs"]:
                    self.assertFalse(run["initial_interface_matches"])
                    self.assertIsNone(run["first_step"])
                    self.assertIsNone(run["second_step"])
                    self.assertFalse(run["same_interface_reuse"])

    def test_reject_trace_and_batch_corruption(self):
        for mutation in ("pair", "inflated", "omitted"):
            run = copy.deepcopy(self.positive)
            if mutation == "pair":
                run["trace"][0] = [99999, 99998]
            elif mutation == "inflated":
                run["rounds"][-1] += 1
            else:
                run["rounds"].pop()
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_false_mapping_or_labelled_restoration(self):
        for key in ("before_second", "final_restoration"):
            run = copy.deepcopy(self.positive)
            run[key]["mapping"][0][1] = self.control["meta"]["tail"]
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_independent_matcher_rejects_hidden_false_negative(self):
        u = Universe.from_state(self.positive["initial"])
        with patch("g207_audit.match_interface", return_value=None):
            with self.assertRaises(AssertionError):
                checked_map(u, self.control["meta"], 0)

    def test_independent_matcher_rejects_false_positive(self):
        blocked = next(c for c in self.z["loop_controls"] if c["blocked"])
        u = Universe.from_state(blocked["runs"][0]["initial"])
        false_map = {blocked["meta"]["module_ids"][0]: blocked["meta"]["module_ids"][0]}
        with patch("g207_audit.match_interface", return_value=false_map):
            with self.assertRaises(AssertionError):
                checked_map(u, blocked["meta"], 0)

    def test_reject_fabricated_resource_ledger(self):
        for key, value in (("original_survivors_in_body", [1]), ("original_module_outside_body", [1]),
                           ("output_agents", []), ("output_codes", []), ("unaccounted_agents", [999]),
                           ("outputs_native_and_separate", False), ("full_turnover", False)):
            run = copy.deepcopy(self.positive)
            run["before_second"][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_false_reuse_readiness_or_consumption(self):
        for key, value in (("initial_interface_matches", False), ("first_step", -1),
                           ("second_step", -1), ("same_interface_reuse", False),
                           ("causally_ready_reuse", True), ("premature_second_enabled_after", []),
                           ("unused_originals_spent_after_second", [1]), ("prepared_support_consumed", [99])):
            run = copy.deepcopy(self.positive)
            run[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_corrupt_births_and_final_state(self):
        run = copy.deepcopy(self.positive)
        run["events"][0]["born"] = []
        with self.assertRaises(AssertionError):
            self.replay(run)
        run = copy.deepcopy(self.positive)
        run["final"]["tick"] += 1
        with self.assertRaises(AssertionError):
            self.replay(run)

    def test_reject_missing_or_duplicate_contexts(self):
        for trials in (self.z["trials"][:-1], self.z["trials"] + self.z["trials"][:1]):
            bad = dict(self.z)
            bad["trials"] = trials
            with self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_changed_settings_and_provenance(self):
        for key, value in (("schema", "other"), ("limits", {"steps": 257, "population": 160}),
                           ("policies", ["batch"]), ("stages", ["raw"]), ("kinds", ["gamma"]),
                           ("source_hashes", {name: "0" * 64 for name in self.z["source_hashes"]})):
            bad = dict(self.z)
            bad[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_modified_preparation_metadata(self):
        bad = dict(self.z)
        bad["trials"] = list(self.z["trials"])
        bad["trials"][0] = copy.deepcopy(self.z["trials"][0])
        bad["trials"][0]["meta"]["spectators"] = {}
        with self.assertRaises(AssertionError):
            audit(bad, write=False)

    def test_step_caps_and_exact_budget_normal_form(self):
        initial, meta = self.positive["initial"], self.control["meta"]
        limits = {"steps": len(self.positive["trace"]), "population": 160}
        result = execute(initial, meta, "max", limits)
        self.assertEqual(result["status"], "normal")
        self.replay(result, limits)
        for limits, status in (({"steps": 0, "population": 160}, "step_cap"),
                               ({"steps": 256, "population": 1}, "population_cap")):
            result = execute(initial, meta, "max", limits)
            self.assertEqual(result["status"], status)
            self.replay(result, limits)
            result["status"] = "normal"
            with self.assertRaises(AssertionError):
                self.replay(result, limits)


if __name__ == "__main__":
    unittest.main()
