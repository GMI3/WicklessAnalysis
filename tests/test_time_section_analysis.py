import unittest

import pandas as pd

from time_section_analysis import assign_session_sections, section_stability_summary


class TimeSectionTests(unittest.TestCase):
    def test_session_aligned_boundaries_and_midnight(self):
        values = pd.Series(pd.to_datetime([
            "2026-01-02T23:05:00Z",  # 17:05 Chicago
            "2026-01-03T01:00:00Z",  # 19:00 Chicago
            "2026-01-03T05:30:00Z",  # 23:30 Chicago
            "2026-01-03T21:30:00Z",  # 15:30 Chicago
        ], utc=True))
        result = assign_session_sections(values, "America/Chicago", "17:00", "16:00", 120)
        self.assertEqual(result.time_section.tolist(), [
            "17:00-19:00", "19:00-21:00", "23:00-01:00", "15:00-16:00",
        ])
        self.assertEqual(result.section_order.tolist(), [0, 1, 3, 11])

    def test_stability_counts_positive_months(self):
        markouts = pd.DataFrame({
            "section_order": [0, 0, 0, 0],
            "time_section": ["17:00-19:00"] * 4,
            "direction": ["long"] * 4,
            "directional_cumulative_close_move_ticks": [2.0, 4.0, -1.0, -3.0],
        })
        monthly = pd.DataFrame({
            "section_order": [0, 0, 0],
            "time_section": ["17:00-19:00"] * 3,
            "direction": ["long"] * 3,
            "average_directional_cumulative_close_ticks": [3.0, -2.0, 1.0],
        })
        result = section_stability_summary(markouts, monthly).iloc[0]
        self.assertEqual(result.observation_count, 4)
        self.assertEqual(result.months_observed, 3)
        self.assertEqual(result.positive_month_count, 2)
        self.assertAlmostEqual(result.positive_month_rate, 2 / 3)


if __name__ == "__main__":
    unittest.main()
