import unittest

import numpy as np
import pandas as pd

from atr_trailing_analysis import (
    WilderAtrState,
    assign_locked_atr_bins,
    simulate_body_trailing_trade,
)


def minute_path(rows, start="2026-01-02 10:05"):
    times = pd.date_range(start, periods=len(rows), freq="min", tz="America/Chicago")
    values = np.asarray(rows, dtype=float)
    return {
        "times": times.as_unit("ns").asi8,
        "open": values[:, 0], "high": values[:, 1],
        "low": values[:, 2], "close": values[:, 3],
    }


class AtrTrailingTests(unittest.TestCase):
    def test_wilder_atr_uses_sma_seed_then_recursive_update(self):
        state = WilderAtrState(3)
        self.assertIsNone(state.update("NQH6", 11, 9, 10))
        self.assertIsNone(state.update("NQH6", 13, 10, 12))
        self.assertEqual(state.update("NQH6", 14, 11, 13), 8 / 3)
        self.assertAlmostEqual(state.update("NQH6", 17, 12, 16), (2 * (8 / 3) + 5) / 3)

    def test_atr_resets_on_contract_change(self):
        state = WilderAtrState(2)
        state.update("NQH6", 11, 9, 10)
        self.assertIsNotNone(state.update("NQH6", 12, 10, 11))
        self.assertIsNone(state.update("NQM6", 101, 99, 100))

    def test_long_original_stop_wins_same_minute_activation_ambiguity(self):
        path = minute_path([(10.0, 11.25, 8.75, 10.5)])
        result = simulate_body_trailing_trade(
            path, direction="long", entry_time=pd.Timestamp("2026-01-02 10:05", tz="America/Chicago"),
            force_close_time=pd.Timestamp("2026-01-02 15:45", tz="America/Chicago"),
            entry_price=10.0, initial_stop=9.0, body_points=1.0, tick_size=0.25,
        )
        self.assertEqual(result["exit_reason"], "initial_stop")
        self.assertEqual(result["exit_price"], 9.0)
        self.assertEqual(result["pnl_ticks"], -4.0)

    def test_long_activates_then_trails_by_one_body(self):
        path = minute_path([
            (10.0, 11.5, 9.5, 11.25),
            (11.25, 11.5, 10.5, 10.75),
        ])
        result = simulate_body_trailing_trade(
            path, direction="long", entry_time=pd.Timestamp("2026-01-02 10:05", tz="America/Chicago"),
            force_close_time=pd.Timestamp("2026-01-02 15:45", tz="America/Chicago"),
            entry_price=10.0, initial_stop=9.0, body_points=1.0, tick_size=0.25,
        )
        self.assertEqual(result["exit_reason"], "trailing_stop")
        self.assertEqual(result["exit_price"], 10.5)
        self.assertEqual(result["pnl_ticks"], 2.0)

    def test_short_activates_then_trails_by_one_body(self):
        path = minute_path([
            (10.0, 10.5, 8.5, 8.75),
            (8.75, 9.5, 8.5, 9.25),
        ])
        result = simulate_body_trailing_trade(
            path, direction="short", entry_time=pd.Timestamp("2026-01-02 10:05", tz="America/Chicago"),
            force_close_time=pd.Timestamp("2026-01-02 15:45", tz="America/Chicago"),
            entry_price=10.0, initial_stop=11.0, body_points=1.0, tick_size=0.25,
        )
        self.assertEqual(result["exit_reason"], "trailing_stop")
        self.assertEqual(result["exit_price"], 9.5)
        self.assertEqual(result["pnl_ticks"], 2.0)

    def test_locked_bins_use_only_development_boundaries(self):
        trades = pd.DataFrame({
            "session_date": ["2024-01-01"] * 5 + ["2026-01-01"] * 2,
            "atr_ticks": [10, 20, 30, 40, 50, 1, 100],
        })
        result, boundaries = assign_locked_atr_bins(trades, "2025-12-31", (0.2, 0.4, 0.6, 0.8))
        self.assertEqual(boundaries, [18.0, 26.0, 34.0, 42.0])
        self.assertEqual(str(result.iloc[5].atr_bin), "Q1")
        self.assertEqual(str(result.iloc[6].atr_bin), "Q5")


if __name__ == "__main__":
    unittest.main()
