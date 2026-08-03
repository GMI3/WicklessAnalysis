import unittest

import pandas as pd

from relative_volume_analysis import assign_locked_rvol_bins, causal_session_bucket_rvol


def session(day, volumes):
    starts = pd.date_range(f"{day} 17:00", periods=len(volumes), freq="5min", tz="America/Chicago")
    return day, pd.DataFrame({"bucket": range(len(volumes)), "bar_start": starts, "volume": volumes})


class RelativeVolumeTests(unittest.TestCase):
    def test_baseline_uses_prior_sessions_same_bucket_only(self):
        result = causal_session_bucket_rvol([
            session("2026-01-01", [100, 200]),
            session("2026-01-02", [300, 400]),
            session("2026-01-03", [500, 1000]),
        ], 2)
        third = result[result.session_date.eq("2026-01-03")].reset_index(drop=True)
        self.assertEqual(third.loc[0, "volume_baseline"], 200.0)
        self.assertEqual(third.loc[1, "volume_baseline"], 300.0)
        self.assertEqual(third.loc[0, "relative_volume"], 2.5)
        self.assertAlmostEqual(third.loc[1, "relative_volume"], 1000 / 300)

    def test_current_session_does_not_leak_between_buckets(self):
        result = causal_session_bucket_rvol([
            session("2026-01-01", [100, 100]),
            session("2026-01-02", [200, 200]),
        ], 1)
        second = result[result.session_date.eq("2026-01-02")]
        self.assertEqual(second.volume_baseline.tolist(), [100.0, 100.0])

    def test_locked_bins_ignore_holdout_values(self):
        trades = pd.DataFrame({
            "session_date": ["2024-01-01"] * 5 + ["2026-01-01"] * 2,
            "relative_volume": [0.5, 0.75, 1.0, 1.25, 1.5, 0.1, 5.0],
        })
        result, boundaries = assign_locked_rvol_bins(trades, "2025-12-31", (0.2, 0.4, 0.6, 0.8))
        self.assertEqual(boundaries, [0.7, 0.9, 1.1, 1.3])
        self.assertEqual(str(result.iloc[5].rvol_bin), "Q1")
        self.assertEqual(str(result.iloc[6].rvol_bin), "Q5")


if __name__ == "__main__":
    unittest.main()
