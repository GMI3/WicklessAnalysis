import unittest

import numpy as np
import pandas as pd

from ema_distance_analysis import LiveIndicatorState, build_multi_timeframe_frame, ema_state, zscore_band
from five_minute_markout import summarize


class EmaDistanceTests(unittest.TestCase):
    def test_live_updates_do_not_finalize_same_bar_twice(self):
        state = LiveIndicatorState(ema_length=3, standard_deviation_length=3)
        state.update("a", 1.0)
        state.update("b", 2.0)
        state.update("c", 3.0)
        before = state.snapshot()
        state.update("c", 4.0)
        after = state.snapshot()
        self.assertEqual(before["previous_completed_ema"], after["previous_completed_ema"])
        self.assertEqual(after["live_ema"], 2.75)
        self.assertAlmostEqual(after["rolling_std"], np.std([1.0, 2.0, 4.0], ddof=0))

    def test_live_snapshot_uses_previous_closes_plus_current_close(self):
        state = LiveIndicatorState(ema_length=3, standard_deviation_length=3)
        state.update("a", 10.0)
        state.update("b", 12.0)
        state.update("c", 14.0)
        result = state.snapshot()
        self.assertAlmostEqual(result["previous_completed_ema"], 11.0)
        self.assertAlmostEqual(result["live_ema"], 12.5)
        self.assertAlmostEqual(result["rolling_std"], np.std([10.0, 12.0, 14.0], ddof=0))
        self.assertTrue(result["ema_rising"])
        self.assertTrue(result["price_above_ema"])

    def test_uptrend_requires_above_and_rising(self):
        self.assertEqual(ema_state(True, True), "uptrend")
        self.assertEqual(ema_state(True, False), "above_ema_not_rising")
        self.assertEqual(ema_state(False, True), "below_ema_rising")
        self.assertEqual(ema_state(False, False), "below_ema_not_rising")

    def test_zscore_band_boundaries(self):
        values = pd.Series([-2.1, -2.0, -1.0, 0.0, 1.0, 2.0])
        self.assertEqual(zscore_band(values).tolist(), [
            "below_-2", "-2_to_-1", "-1_to_0", "0_to_1", "1_to_2", "above_2",
        ])

    def test_multitimeframe_frame_retains_summary_outcomes(self):
        rows = []
        for timeframe, uptrend in [("5m", 1), ("15m", 0)]:
            rows.append({
                "analysis_period": "test", "session_date": "2026-01-02",
                "signal_time": "2026-01-01T17:00:00-06:00", "direction": "long",
                "entry_time": "2026-01-01T17:05:00-06:00", "signal_close": 100.0,
                "wick_ticks": 1.0, "body_ticks": 4.0,
                "raw_cumulative_close_move_points": 1.0,
                "directional_cumulative_close_move_ticks": 4.0,
                "directional_individual_bar_close_move_ticks": 2.0,
                "cumulative_mfe_ticks": 8.0, "cumulative_mae_ticks": 3.0,
                "indicator_timeframe": timeframe, "ema_zscore": 0.5,
                "distance_from_ema_ticks": 10.0, "ema_rising": uptrend,
                "price_above_ema": uptrend, "uptrend": uptrend,
            })
        result = build_multi_timeframe_frame(pd.DataFrame(rows))
        summary = summarize(result, ["analysis_period", "uptrend_timeframe_count"])
        self.assertEqual(summary.observation_count.iloc[0], 1)
        self.assertEqual(summary.average_directional_cumulative_close_ticks.iloc[0], 4.0)


if __name__ == "__main__":
    unittest.main()
