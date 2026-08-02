import unittest

import pandas as pd

from five_minute_markout import MarkoutConfig, analyze_bars, cumulative_threshold_summaries


def config(**overrides):
    values = dict(
        input="unused", output_dir="unused", start="2026-01-02", end="2026-01-02",
        wick_ticks=0, tick_size=0.25, timezone="America/Chicago", session_start="17:00",
        force_close="15:45", session_end="16:00", chunk_size=100, test_name="unit",
        change_notes=(), overwrite=False, include_incomplete_sessions=False,
    )
    values.update(overrides); return MarkoutConfig(**values)


def bars(rows):
    starts = pd.date_range("2026-01-02 10:00", periods=len(rows), freq="5min", tz="America/Chicago")
    frame = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    frame["bar_start"] = starts; frame["bar_close"] = starts + pd.Timedelta(minutes=5)
    frame["bucket"] = range(len(frame)); frame["symbol"] = "NQH6"; frame["volume"] = 10
    frame["session_date"] = "2026-01-02"; return frame


class MarkoutTests(unittest.TestCase):
    def test_long_cumulative_and_individual_moves_exclude_signal_bar(self):
        frame = bars([
            (10.00, 11.00, 10.00, 10.50),
            (10.50, 11.25, 10.25, 11.00),
            (11.00, 11.50, 10.75, 11.25),
        ])
        signals, markouts = analyze_bars(frame, config())
        signal = next(row for row in signals if row["signal_time"].startswith("2026-01-02T10:00"))
        rows = [row for row in markouts if row["signal_time"] == signal["signal_time"]]
        self.assertEqual(rows[0]["directional_cumulative_close_move_ticks"], 2.0)
        self.assertEqual(rows[1]["directional_cumulative_close_move_ticks"], 3.0)
        self.assertEqual(rows[1]["directional_individual_bar_close_move_ticks"], 1.0)
        self.assertEqual(rows[1]["cumulative_mfe_ticks"], 4.0)
        self.assertEqual(rows[1]["cumulative_mae_ticks"], 1.0)

    def test_short_direction_is_positive_when_price_falls(self):
        frame = bars([
            (10.00, 10.00, 9.00, 9.50),
            (9.50, 9.75, 8.75, 9.00),
            (9.00, 9.25, 8.50, 8.75),
        ])
        signals, markouts = analyze_bars(frame, config())
        signal = next(row for row in signals if row["signal_time"].startswith("2026-01-02T10:00"))
        rows = [row for row in markouts if row["signal_time"] == signal["signal_time"]]
        self.assertEqual(rows[0]["directional_cumulative_close_move_ticks"], 2.0)
        self.assertEqual(rows[1]["directional_cumulative_close_move_ticks"], 3.0)
        self.assertEqual(rows[1]["cumulative_mfe_ticks"], 4.0)
        self.assertEqual(rows[1]["cumulative_mae_ticks"], 1.0)

    def test_missing_bucket_stops_later_horizons(self):
        frame = bars([
            (10.00, 11.00, 10.00, 10.50),
            (10.50, 11.00, 10.25, 10.75),
            (10.75, 11.25, 10.50, 11.00),
        ])
        frame.loc[2, "bucket"] = 3
        signals, markouts = analyze_bars(frame, config())
        signal = next(row for row in signals if row["signal_time"].startswith("2026-01-02T10:00"))
        rows = [row for row in markouts if row["signal_time"] == signal["signal_time"]]
        self.assertEqual([row["horizon_bars"] for row in rows], [1])

    def test_cumulative_wick_thresholds_are_nested(self):
        frame = pd.DataFrame({
            "wick_ticks": [0.0, 1.0, 2.0], "horizon_bars": [1, 1, 1],
            "horizon_minutes": [5, 5, 5], "direction": ["long"] * 3,
            "month": ["2026-01"] * 3, "session_date": ["2026-01-02"] * 3,
            "directional_cumulative_close_move_ticks": [1.0, 2.0, 3.0],
            "directional_individual_bar_close_move_ticks": [1.0, 2.0, 3.0],
            "raw_cumulative_close_move_points": [0.25, 0.50, 0.75],
            "cumulative_mfe_ticks": [2.0, 3.0, 4.0],
            "cumulative_mae_ticks": [1.0, 1.0, 1.0],
        })
        overall, _, _ = cumulative_threshold_summaries(frame, 2)
        self.assertEqual(overall.observation_count.tolist(), [1, 2, 3])
        self.assertEqual(overall.maximum_wick_ticks.tolist(), [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
