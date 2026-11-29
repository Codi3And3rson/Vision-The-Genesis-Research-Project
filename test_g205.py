"""G-205 replay, stopping-boundary and corrupted-certificate regression tests."""
import copy
import json
import unittest

from g205_audit import audit, verify_run
from g205_research import ROOT, execute


class G205(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = json.loads((ROOT / "g205_evidence.json").read_text(encoding="utf-8"))
        cls.first = cls.z["trials"][0]

    def bad_evidence(self):
        bad = dict(self.z)
        bad["trials"] = list(self.z["trials"])
        bad["trials"][0] = copy.deepcopy(self.first)
        return bad

    def replay(self, run):
        first = self.first
        return verify_run(first["runs"][0]["initial"], first["meta"], run, self.z["limits"])

    def test_complete_independent_audit(self):
        actual = audit(self.z, write=False)
        retained = json.loads((ROOT / "g205_audit.json").read_text(encoding="utf-8"))
        self.assertEqual(actual, retained)
        self.assertEqual(actual["stats"]["single_port_trials"], 3 * actual["stats"]["boundary_labels"])
        self.assertEqual(actual["consumers"]["input_required"], actual["consumers"]["comparisons"])

    def test_reject_invalid_trace_and_omitted_batch(self):
        run = copy.deepcopy(self.first["runs"][0])
        run["trace"][0] = [99999, 99998]
        with self.assertRaises(AssertionError):
            self.replay(run)
        run = copy.deepcopy(self.first["runs"][0])
        run["rounds"].pop()
        with self.assertRaises(AssertionError):
            self.replay(run)

    def test_reject_initial_and_final_state_changes(self):
        for key in ("initial", "final"):
            run = copy.deepcopy(self.first["runs"][0])
            run[key]["tick"] += 1
            with self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_fabricated_acceptance_and_descriptors(self):
        for key, value in (("accepted_step", None), ("observation", {}),
                           ("endpoint", []), ("module_survivors", [99999]),
                           ("rules", {}), ("peak", 99999)):
            run = copy.deepcopy(self.first["runs"][0])
            run[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.replay(run)

    def test_reject_contract_and_metadata_mutations(self):
        bad = self.bad_evidence()
        bad["trials"][0]["contract"]["input_consumed"] = False
        with self.assertRaises(AssertionError):
            audit(bad, write=False)
        bad = self.bad_evidence()
        bad["trials"][0]["meta"]["initially_ready"] = False
        with self.assertRaises(AssertionError):
            audit(bad, write=False)

    def test_reject_settings_and_provenance_changes(self):
        mutations = (("source_sha256", "0" * 64), ("kernel_sha256", "0" * 64),
                     ("limits", {"steps": 257, "population": 160}),
                     ("policies", ["batch"]), ("kinds", ["epsilon"]),
                     ("schema", "other"))
        for key, value in mutations:
            bad = dict(self.z)
            bad[key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_missing_or_duplicate_trials(self):
        for trials in (self.z["trials"][:-1], self.z["trials"] + [self.z["trials"][0]]):
            bad = dict(self.z)
            bad["trials"] = trials
            with self.assertRaises(AssertionError):
                audit(bad, write=False)

    def test_reject_missing_consumers(self):
        bad = dict(self.z)
        bad["consumers"] = self.z["consumers"][:-1]
        with self.assertRaises(AssertionError):
            audit(bad, write=False)

    def test_normal_at_exact_final_step_budget(self):
        run = self.first["runs"][0]
        limits = {"steps": len(run["trace"]), "population": 160}
        actual = execute(run["initial"], self.first["meta"], limits=limits)
        self.assertEqual(actual["status"], "normal")
        verify_run(run["initial"], self.first["meta"], actual, limits)
        actual["status"] = "step_cap"
        with self.assertRaises(AssertionError):
            verify_run(run["initial"], self.first["meta"], actual, limits)

    def test_step_and_population_caps_are_not_normal_forms(self):
        initial, metadata = self.first["runs"][0]["initial"], self.first["meta"]
        for limits, status in (({"steps": 0, "population": 160}, "step_cap"),
                               ({"steps": 256, "population": len(initial["agents"]) - 1}, "population_cap")):
            run = execute(initial, metadata, limits=limits)
            self.assertEqual(run["status"], status)
            self.assertFalse(run["trace"])
            verify_run(initial, metadata, run, limits)
            run["status"] = "normal"
            with self.assertRaises(AssertionError):
                verify_run(initial, metadata, run, limits)


if __name__ == "__main__":
    unittest.main()
