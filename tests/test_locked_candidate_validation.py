import unittest

from locked_candidate_validation import candidate_conditions


def conditions(**overrides):
    values = dict(
        open_price=100.0, low_price=99.5, close_price=102.0,
        atr_points=10.0, relative_volume=0.8, tick_size=0.25,
        maximum_wick_ticks=4.0, maximum_body_atr=0.24362419804196128,
        minimum_rvol_exclusive=0.6830348901606055,
        maximum_rvol_inclusive=0.9186746987951806,
    )
    values.update(overrides)
    return candidate_conditions(**values)


class LockedCandidateTests(unittest.TestCase):
    def test_locked_candidate_passes(self):
        result = conditions()
        self.assertTrue(all(result.values()))

    def test_body_atr_upper_boundary_is_inclusive(self):
        maximum = 0.24362419804196128
        result = conditions(close_price=100 + maximum * 10)
        self.assertTrue(result["body_atr_pass"])
        self.assertFalse(conditions(close_price=100 + maximum * 10 + 1e-6)["body_atr_pass"])

    def test_rvol_lower_exclusive_and_upper_inclusive(self):
        lower, upper = 0.6830348901606055, 0.9186746987951806
        self.assertFalse(conditions(relative_volume=lower)["rvol_pass"])
        self.assertTrue(conditions(relative_volume=lower + 1e-9)["rvol_pass"])
        self.assertTrue(conditions(relative_volume=upper)["rvol_pass"])
        self.assertFalse(conditions(relative_volume=upper + 1e-9)["rvol_pass"])

    def test_red_and_excess_wick_are_rejected(self):
        self.assertFalse(conditions(close_price=99.0)["green_wickless"])
        self.assertFalse(conditions(low_price=98.75)["green_wickless"])


if __name__ == "__main__":
    unittest.main()
