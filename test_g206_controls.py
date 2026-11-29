"""Finite second-input instrumentation and malformed-certificate checks."""
import json
import unittest

from genesis_kernel import Universe
from g206_controls import audit_controls, build_control, control_certificate, run_controls, verify_control


class SecondInputControls(unittest.TestCase):
    def test_two_original_inputs_native_sequence(self):
        cert = control_certificate()
        labels = cert["labels"]
        for run in cert["runs"]:
            self.assertEqual(run["outcome"]["second_step"], 2)
            self.assertEqual(run["trace"][2], sorted((labels["second_input"], labels["module_cells"][1])))
            self.assertEqual(run["outcome"]["finite_cell_consumption"], 2)
            self.assertFalse(run["outcome"]["module_restored"])
            self.assertFalse(run["outcome"]["same_cell_processed_twice"])
        verify_control(cert)

    def test_second_input_cannot_fire_before_gate(self):
        u, labels = build_control()
        second, m2 = labels["second_input"], labels["module_cells"][1]
        with self.assertRaises(ValueError):
            u.rewrite(second, m2)
        u.rewrite(*u.active_pairs()[0])
        with self.assertRaises(ValueError):
            u.rewrite(second, m2)
        u.rewrite(*u.active_pairs()[0])
        self.assertEqual(u.wires[(second, 0)], (m2, 0))

    def test_inactive_first_prevents_release(self):
        for second in (True, False):
            cert = control_certificate(False, second)
            for run in cert["runs"]:
                self.assertEqual(run["trace"], [])
                self.assertEqual(run["final"], cert["initial"])
            verify_control(cert)

    def test_inactive_second_leaves_residual_cell(self):
        cert = control_certificate(True, False)
        for run in cert["runs"]:
            self.assertEqual(len(run["trace"]), 2)
            self.assertTrue(run["outcome"]["first_acknowledged"])
            self.assertFalse(run["outcome"]["second_input_processed"])
            self.assertEqual(run["outcome"]["remaining_original_cells"], [cert["labels"]["module_cells"][1]])
        verify_control(cert)

    def test_json_and_totals(self):
        data = json.loads(json.dumps(run_controls()))
        self.assertEqual(audit_controls(data), {"cases": 4, "runs": 16, "steps": 20,
                                              "second_input_positive_cases": 1,
                                              "inactive_first_cases": 2,
                                              "inactive_second_cases": 1})

    def test_reject_premature_second_contact(self):
        cert = control_certificate()
        cert["runs"][0]["trace"][0], cert["runs"][0]["trace"][2] = cert["runs"][0]["trace"][2], cert["runs"][0]["trace"][0]
        with self.assertRaises(AssertionError):
            verify_control(cert)

    def test_reject_false_restoration(self):
        cert = control_certificate()
        cert["runs"][0]["outcome"]["module_restored"] = True
        with self.assertRaises(AssertionError):
            verify_control(cert)

    def test_reject_modified_prepared_graph(self):
        cert = control_certificate()
        cert["initial"]["agents"][0][1] = "delta"
        with self.assertRaises(AssertionError):
            verify_control(cert)

    def test_reject_inflated_batch_boundary(self):
        cert = control_certificate()
        cert["runs"][0]["rounds"][-1] += 1
        with self.assertRaises(AssertionError):
            verify_control(cert)


if __name__ == "__main__":
    unittest.main()
