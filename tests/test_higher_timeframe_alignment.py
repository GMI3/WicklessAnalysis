import unittest

import pandas as pd

from higher_timeframe_alignment import (
    add_context_for_session,
    classify_alignment,
    live_direction,
)


class HigherTimeframeAlignmentTests(unittest.TestCase):
    def test_alignment_direction(self):
        self.assertEqual(classify_alignment("long", "green"), "with")
        self.assertEqual(classify_alignment("short", "red"), "with")
        self.assertEqual(classify_alignment("long", "red"), "against")
        self.assertEqual(classify_alignment("short", "green"), "against")
        self.assertEqual(classify_alignment("long", "neutral"), "neutral")

    def test_live_direction(self):
        self.assertEqual(live_direction(101.0, 100.0), "green")
        self.assertEqual(live_direction(99.0, 100.0), "red")
        self.assertEqual(live_direction(100.0, 100.0), "neutral")

    def test_boundary_signal_uses_candle_containing_signal(self):
        starts = pd.date_range("2026-01-01 17:00", periods=13, freq="5min", tz="America/Chicago")
        bars = pd.DataFrame({
            "bucket": range(13),
            "bar_start": starts,
            "open": [100.0 + index for index in range(13)],
        })
        markout = pd.DataFrame({
            "analysis_period": ["test"], "session_date": ["2026-01-02"],
            "month": ["2026-01"], "direction": ["long"],
            "signal_time": [starts[11].isoformat()], "signal_close": [115.0],
            "directional_cumulative_close_move_ticks": [4.0],
            "_signal_ns": [int(pd.Series(pd.to_datetime([starts[11]], utc=True)).astype("int64").iloc[0])],
        })
        result = add_context_for_session(markout, bars, [60], 1380, 0.25)
        hourly = next(row for row in result if row["higher_timeframe"] == "1h")
        self.assertEqual(hourly["higher_timeframe_bar_start"], starts[0].isoformat())
        self.assertEqual(hourly["higher_timeframe_open"], 100.0)
        self.assertEqual(hourly["alignment"], "with")


if __name__ == "__main__":
    unittest.main()
