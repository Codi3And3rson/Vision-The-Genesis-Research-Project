"""Checks that exact structural recurrence is not mistaken for input reuse."""
import copy
import json
import unittest

from genesis_kernel import Universe
from g207_controls import audit_controls, run_controls
from g207_interface import make_template, match_interface


class RestorationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = run_controls()

    def test_native_closed_full_turnover(self):
        summary = audit_controls(self.data)
        self.assertEqual(summary["closed_restoration_cycles"], 4)
        self.assertEqual(summary["closed_full_turnover_cycles"], 4)
        self.assertEqual(summary["closed_steps"], 16)
        for oscillator in self.data["oscillators"]:
            self.assertEqual(oscillator["exposed_input_slots"], 0)
            self.assertFalse(oscillator["input_reuse_demonstrated"])

    def test_sequential_stock_is_not_restoration(self):
        reserve = self.data["reserve"]
        self.assertTrue(reserve["second_spends_original_reserve"])
        self.assertFalse(reserve["full_turnover_before_second"])
        self.assertFalse(reserve["input_interface_restoration_demonstrated"])
        self.assertEqual(audit_controls(self.data)["reserve_steps"], 12)

    def test_json_round_trip(self):
        data = json.loads(json.dumps(self.data))
        self.assertEqual(audit_controls(data), self.data["summary"])

    def test_reject_corrupt_port_mapping(self):
        data = copy.deepcopy(self.data)
        pair = data["oscillators"][0]["cycles"][0]["mapping"][0]
        pair[1] += 1
        with self.assertRaises(AssertionError):
            audit_controls(data)

    def test_reject_fabricated_open_service(self):
        data = copy.deepcopy(self.data)
        data["oscillators"][0]["input_reuse_demonstrated"] = True
        with self.assertRaises(AssertionError):
            audit_controls(data)

    def test_reject_fabricated_reserve_renewal(self):
        for key, value in (("untouched_original_cells_before_second", []),
                           ("second_spends_original_reserve", False),
                           ("full_turnover_before_second", True),
                           ("input_interface_restoration_demonstrated", True)):
            data = copy.deepcopy(self.data)
            data["reserve"][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                audit_controls(data)

    def test_reject_trace_mutation(self):
        data = copy.deepcopy(self.data)
        data["oscillators"][0]["trace"][0] = [3, 4]
        with self.assertRaises(AssertionError):
            audit_controls(data)

    def test_reject_source_or_summary_mutation(self):
        for field in ("g064_source_sha256", "summary"):
            data = copy.deepcopy(self.data)
            data[field] = "0" * 64 if field == "g064_source_sha256" else {}
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_controls(data)


class InterfaceDetectorFixtures(unittest.TestCase):
    """Static relabelling fixtures, not native restoration or input witnesses."""
    def fixture(self):
        u = Universe(capacity=256, fuel=64)
        a, b = u.new_agent("gamma"), u.new_agent("delta")
        u.connect((a, 2), (b, 1))
        slots = {"input": (a, 0), "left": (a, 1), "output": (b, 0), "right": (b, 2)}
        outside = {}
        for name, peer in slots.items():
            anchor = u.new_agent("gamma")
            u.connect((anchor, 0), (anchor, 2))
            u.connect(peer, (anchor, 1))
            outside[name] = (anchor, 1)
        return u, make_template(u, [a, b], slots), outside

    def relabel_body(self, u):
        relabel = {1: 101, 2: 103}
        state = u.state()
        state["agents"] = [[relabel.get(a, a), species] for a, species in state["agents"]]
        state["wires"] = [[[relabel.get(a, a), p], [relabel.get(b, b), q]]
                          for (a, p), (b, q) in state["wires"]]
        state["next_id"] = 104
        return Universe.from_state(state)

    def test_exact_labels_survive_body_relabelling(self):
        u, template, outside = self.fixture()
        live = self.relabel_body(u)
        self.assertEqual(match_interface(template, live, outside), {1: 101, 2: 103})
        self.assertFalse({1, 2} & set(live.agents))

    def test_named_slot_permutation_is_not_restoration(self):
        u, template, outside = self.fixture()
        swapped = dict(outside)
        swapped["input"], swapped["output"] = swapped["output"], swapped["input"]
        self.assertIsNone(match_interface(template, u, swapped))

    def test_port_indices_and_every_slot_are_required(self):
        u, template, outside = self.fixture()
        bad = dict(outside)
        bad["input"] = (bad["input"][0], 0)
        self.assertIsNone(match_interface(template, u, bad))
        bad = dict(outside)
        del bad["left"]
        self.assertIsNone(match_interface(template, u, bad))
        bad = dict(outside)
        bad["left"] = bad["input"]
        self.assertIsNone(match_interface(template, u, bad))

    def test_excluded_context_cannot_be_the_body(self):
        u, template, outside = self.fixture()
        self.assertIsNone(match_interface(template, u, outside, excluded={1}))

    def test_extra_body_cut_is_rejected(self):
        u, template, outside = self.fixture()
        p, q = (1, 2), (2, 1)
        del u.wires[p]
        del u.wires[q]
        for peer in (p, q):
            epsilon = u.new_agent("epsilon")
            u.connect(peer, (epsilon, 0))
        self.assertIsNone(match_interface(template, u, outside))

    def test_all_open_components_seeded(self):
        u = Universe(capacity=64, fuel=32)
        internal = [u.new_agent("epsilon"), u.new_agent("epsilon")]
        outside = {}
        for name, body in zip(("input", "other_component"), internal):
            anchor = u.new_agent("gamma")
            u.connect((anchor, 0), (anchor, 2))
            u.connect((body, 0), (anchor, 1))
            outside[name] = (anchor, 1)
        template = make_template(u, internal, {name: (body, 0)
                                              for name, body in zip(outside, internal)})
        self.assertEqual(match_interface(template, u, outside), {1: 1, 2: 2})
        self.assertIsNone(match_interface(template, u, {"input": outside["input"]}))

    def test_sealed_component_and_incomplete_slots_rejected(self):
        u, _, _ = self.fixture()
        with self.assertRaises(ValueError):
            make_template(u, [1, 2], {"input": (1, 0)})
        closed = Universe(capacity=8, fuel=8)
        a, b = closed.new_agent("epsilon"), closed.new_agent("epsilon")
        closed.connect((a, 0), (b, 0))
        with self.assertRaises(ValueError):
            make_template(closed, [a, b], {})


if __name__ == "__main__":
    unittest.main()
