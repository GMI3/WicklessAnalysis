import unittest

import pandas as pd

from body_atr_rvol_interaction import assign_locked_bins, grid


class InteractionTests(unittest.TestCase):
    def test_body_atr_boundaries_ignore_holdout(self):
        trades = pd.DataFrame({
            "session_date": ["2024-01-01"] * 5 + ["2026-01-01"] * 2,
            "body_ticks": [1, 2, 3, 4, 5, 1, 100],
            "atr_ticks": [10] * 7,
            "relative_volume": [0.2, 0.5, 0.8, 1.0, 2.0, 0.1, 5.0],
        })
        result, boundaries = assign_locked_bins(
            trades, "2025-12-31", (0.2, 0.4, 0.6, 0.8), (0.4, 0.7, 0.9, 1.3)
        )
        for actual, expected in zip(boundaries, [0.18, 0.26, 0.34, 0.42]):
            self.assertAlmostEqual(actual, expected)
        self.assertEqual(result.iloc[5].interaction_cell, "B1_R1")
        self.assertEqual(result.iloc[6].interaction_cell, "B5_R5")

    def test_grid_places_cells_on_expected_axes(self):
        summary = pd.DataFrame({
            "analysis_period": ["development_2024_2025"] * 4,
            "direction": ["long"] * 4,
            "interaction_cell": ["B1_R1", "B1_R2", "B2_R1", "B2_R2"],
            "average_pnl_ticks": [1, 2, 3, 4],
        })
        result = grid(summary, "development_2024_2025", "long", "average_pnl_ticks")
        self.assertEqual(result.loc["B1", "R2"], 2)
        self.assertEqual(result.loc["B2", "R1"], 3)


if __name__ == "__main__":
    unittest.main()
