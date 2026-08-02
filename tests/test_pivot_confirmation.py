import unittest

import pandas as pd

from pivot_confirmation_backtest import ConfirmationConfig, analyze_confirmation_session


def config(**overrides):
    values = dict(
        input="unused.csv", output_dir="unused", start="2026-01-02", end="2026-01-02",
        timeframes=(1,), wick_ticks=0, pivot_bars=1, confirmation_wait_bars=5,
        horizons=(2,), tick_size=0.25, timezone="America/Chicago", session_start="17:00",
        force_close="15:45", session_end="16:00", chunk_size=100, test_name="unit",
        change_notes=(), overwrite=False, include_incomplete_sessions=False,
    )
    values.update(overrides)
    return ConfirmationConfig(**values)


def bars(rows):
    starts = pd.date_range("2026-01-02 10:00", periods=len(rows), freq="min", tz="America/Chicago")
    frame = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    frame["bar_start"] = starts
    frame["bar_close"] = starts + pd.Timedelta(minutes=1)
    frame["ts_event"] = starts.tz_convert("UTC")
    frame["symbol"] = "NQH6"; frame["volume"] = 10; frame["session_date"] = "2026-01-02"
    return frame


class ConfirmationTests(unittest.TestCase):
    def test_enters_after_higher_low_confirmation_and_excludes_confirmation_bar_move(self):
        frame = bars([
            (10.00, 10.50, 10.00, 10.50),  # signal
            (10.50, 11.00, 10.25, 10.75),
            (10.75, 11.25, 10.50, 11.00),
            (11.00, 11.00, 10.25, 10.50),  # higher-low center
            (10.50, 10.75, 10.50, 10.75),  # confirms; entry 10.75
            (10.75, 11.25, 10.75, 11.00),
            (11.00, 11.50, 11.00, 11.25),
        ])
        candidates, trades = analyze_confirmation_session(frame, 1, config())
        candidate = next(row for row in candidates if row["signal_time"].startswith("2026-01-02T10:00"))
        self.assertEqual(candidate["status"], "confirmed_favorable")
        trade = next(row for row in trades if row["signal_time"] == candidate["signal_time"])
        self.assertEqual(trade["entry_price"], 10.75)
        self.assertEqual(trade["pnl_ticks"], 2.0)
        self.assertEqual(trade["mfe_ticks"], 3.0)
        self.assertEqual(trade["mae_ticks"], 0.0)

    def test_rejects_signal_when_first_relevant_pivot_breaches_boundary(self):
        frame = bars([
            (10.00, 10.50, 10.00, 10.50),
            (10.50, 10.75, 9.75, 10.00),   # pivot low below signal low
            (10.00, 10.50, 10.00, 10.25),
            (10.25, 10.75, 10.25, 10.50),
        ])
        candidates, trades = analyze_confirmation_session(frame, 1, config(horizons=(1,)))
        candidate = next(row for row in candidates if row["signal_time"].startswith("2026-01-02T10:00"))
        self.assertEqual(candidate["status"], "first_pivot_breached_boundary")
        self.assertFalse(any(row["signal_time"] == candidate["signal_time"] for row in trades))

    def test_labels_confirmation_with_no_subsequent_measurement_bar(self):
        frame = bars([
            (10.00, 10.50, 10.00, 10.50),
            (10.50, 11.00, 10.25, 10.75),
            (10.75, 11.25, 10.50, 11.00),
            (11.00, 11.00, 10.25, 10.50),
            (10.50, 10.75, 10.50, 10.75),
        ])
        candidates, trades = analyze_confirmation_session(frame, 1, config())
        candidate = next(row for row in candidates if row["signal_time"].startswith("2026-01-02T10:00"))
        self.assertEqual(candidate["status"], "confirmed_favorable_no_measurement_bar")
        self.assertFalse(any(row["signal_time"] == candidate["signal_time"] for row in trades))


if __name__ == "__main__":
    unittest.main()
