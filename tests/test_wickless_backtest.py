import unittest

import pandas as pd

from wickless_backtest import (
    RunConfig,
    analyze_session_timeframe,
    build_roll_schedule,
    contract_identity,
    detect_pivots,
    resample_session,
)


def config(**overrides):
    values = dict(
        input="unused.csv", output_dir="unused", start="2026-01-02", end="2026-01-02",
        timeframes=(1,), wick_ticks=0, pivot_bars=1, horizon_bars=5, tick_size=0.25,
        timezone="America/Chicago", session_start="17:00", force_close="15:45",
        session_end="16:00", chunk_size=100, test_name="unit", change_notes=(),
        overwrite=False,
        include_incomplete_sessions=False,
    )
    values.update(overrides)
    return RunConfig(**values)


def bars_from_prices(rows):
    starts = pd.date_range("2026-01-02 10:00", periods=len(rows), freq="min", tz="America/Chicago")
    frame = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    frame["bar_start"] = starts
    frame["bar_close"] = starts + pd.Timedelta(minutes=1)
    frame["ts_event"] = starts.tz_convert("UTC")
    frame["symbol"] = "NQH6"
    frame["volume"] = 10
    frame["session_date"] = "2026-01-02"
    return frame


class WicklessTests(unittest.TestCase):
    def test_contract_year_resolution(self):
        self.assertEqual(contract_identity("NQM0", 2010), (2010, 6))
        self.assertEqual(contract_identity("NQH1", 2020), (2021, 3))
        self.assertIsNone(contract_identity("ESM0", 2010))

    def test_roll_is_effective_next_session_and_never_switches_back(self):
        daily = pd.DataFrame([
            ("2026-03-01", "NQH6", 100, 2026, 3, 2026 * 12 + 3),
            ("2026-03-01", "NQM6", 50, 2026, 6, 2026 * 12 + 6),
            ("2026-03-02", "NQH6", 90, 2026, 3, 2026 * 12 + 3),
            ("2026-03-02", "NQM6", 120, 2026, 6, 2026 * 12 + 6),
            ("2026-03-03", "NQH6", 200, 2026, 3, 2026 * 12 + 3),
            ("2026-03-03", "NQM6", 150, 2026, 6, 2026 * 12 + 6),
        ], columns=["session_date", "symbol", "volume", "expiry_year", "expiry_month", "contract_key"])
        schedule = build_roll_schedule(daily)
        self.assertEqual(schedule.symbol.tolist(), ["NQH6", "NQH6", "NQM6"])

    def test_strict_pivots_exclude_ties(self):
        bars = bars_from_prices([
            (10, 10, 9, 10), (10, 12, 8, 11), (11, 11, 9, 10),
            (10, 12, 8, 11), (11, 10, 9, 10),
        ])
        pivots = detect_pivots(bars, 1)
        self.assertEqual([(p["index"], p["type"]) for p in pivots], [(1, "high"), (1, "low"), (3, "high"), (3, "low")])

    def test_long_wickless_metrics_and_higher_low(self):
        bars = bars_from_prices([
            (10.00, 10.50, 10.00, 10.50),  # wickless long, entry 10.50
            (10.50, 11.00, 10.25, 10.75),
            (10.75, 11.50, 10.50, 11.25),  # pivot high
            (11.25, 11.25, 10.25, 10.50),  # pivot low above signal low
            (10.50, 11.00, 10.50, 10.75),
            (10.75, 10.75, 9.75, 10.00),   # pivot low below signal low
            (10.00, 10.50, 10.00, 10.25),
        ])
        signals, pivots = analyze_session_timeframe(bars, 1, config(horizon_bars=6))
        first = next(row for row in signals if row["signal_time"].startswith("2026-01-02T10:00"))
        self.assertEqual(first["direction"], "long")
        self.assertEqual(first["mfe_ticks"], 4.0)
        self.assertEqual(first["mae_ticks"], 3.0)
        self.assertGreaterEqual(first["structure_success_count"], 1)
        self.assertGreaterEqual(first["structure_success_before_first_breach_count"], 1)
        self.assertGreaterEqual(first["boundary_breach_count"], 1)
        related = [row for row in pivots if row["signal_time"] == first["signal_time"]]
        self.assertTrue(any(row["relation_to_wickless_boundary"] == "above" for row in related))
        self.assertTrue(any(row["relation_to_wickless_boundary"] == "below" for row in related))

    def test_doji_is_ignored(self):
        bars = bars_from_prices([
            (10, 10, 10, 10), (10, 10.5, 9.5, 10), (10, 10.25, 9.75, 10),
        ])
        signals, _ = analyze_session_timeframe(bars, 1, config(horizon_bars=2))
        self.assertEqual(signals, [])

    def test_short_wickless_metrics_and_lower_high(self):
        bars = bars_from_prices([
            (10.00, 10.00, 9.50, 9.50),  # wickless short, entry 9.50
            (9.50, 9.75, 9.00, 9.25),
            (9.25, 9.50, 8.50, 8.75),
            (8.75, 9.75, 8.75, 9.50),    # pivot high below signal high
            (9.50, 9.50, 8.75, 9.00),
            (9.00, 10.25, 9.00, 10.00),  # pivot high above signal high
            (10.00, 10.00, 9.50, 9.75),
        ])
        signals, pivots = analyze_session_timeframe(bars, 1, config(horizon_bars=6))
        first = next(row for row in signals if row["signal_time"].startswith("2026-01-02T10:00"))
        self.assertEqual(first["direction"], "short")
        self.assertEqual(first["mfe_ticks"], 4.0)
        self.assertEqual(first["mae_ticks"], 3.0)
        self.assertGreaterEqual(first["structure_success_before_first_breach_count"], 1)
        self.assertGreaterEqual(first["boundary_breach_count"], 1)
        related_highs = [
            row for row in pivots
            if row["signal_time"] == first["signal_time"] and row["pivot_type"] == "high"
        ]
        self.assertTrue(any(row["relation_to_wickless_boundary"] == "below" for row in related_highs))
        self.assertTrue(any(row["relation_to_wickless_boundary"] == "above" for row in related_highs))

    def test_resample_stays_session_aligned_when_first_minute_is_missing(self):
        raw = pd.DataFrame({
            "ts_event": pd.to_datetime(["2026-01-02T23:01:00Z", "2026-01-02T23:02:00Z"]),
            "open": [10.0, 10.25], "high": [10.5, 10.75], "low": [9.75, 10.0],
            "close": [10.25, 10.5], "volume": [5, 6], "symbol": ["NQH6", "NQH6"],
            "session_date": ["2026-01-03", "2026-01-03"],
        })
        result = resample_session(
            raw, 5, "America/Chicago", pd.Timestamp("17:00").time(), pd.Timestamp("16:00").time()
        )
        self.assertEqual(result.iloc[0].bar_start.strftime("%H:%M"), "17:00")
        self.assertEqual(result.iloc[0].bar_close.strftime("%H:%M"), "17:05")


if __name__ == "__main__":
    unittest.main()
