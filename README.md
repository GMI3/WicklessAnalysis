# NQ wickless candle analysis

`wickless_backtest.py` builds an approximate, non-back-adjusted continuous NQ
series from individual quarterly contracts, resamples it, identifies wickless
candles, and measures subsequent price and pivot behavior.

## Definitions

- Long signal: `close > open` and `open - low <= wick_ticks × 0.25`.
- Short signal: `close < open` and `high - open <= wick_ticks × 0.25`.
- Dojis are ignored.
- A pivot high is strictly above the highs of `N` bars on both sides. A pivot
  low is strictly below their lows. Ties do not qualify.
- Entry is the signal candle's close.
- MFE, MAE, and end-of-horizon P&L use only bars after entry and are capped at
  the configured 15:45 force-close time.
- Pivot centers are limited by the requested bar horizon. Their confirmation
  bars may extend beyond the horizon but not beyond the 16:00 session end.
- Pivot observations do not trigger exits. Costs, stops, and targets are not
  modeled.

For longs, pivot lows above the wickless candle's low are marked as successful
higher lows; pivot lows equal to or below it are boundary breaches. For shorts,
pivot highs below the wickless candle's high are successful lower highs; equal
or higher pivot highs are boundary breaches.

## Continuous-contract approximation

The initial contract is the highest-volume quarterly NQ contract in the first
available session. The series subsequently rolls forward only. A roll becomes
effective on the session after the next contract's completed session volume
first exceeds the current contract's volume. Prices are not back-adjusted.

This is deliberately labeled an approximation and is not claimed to reproduce
TradingView's proprietary continuous-contract switch calendar or MNQ data.

## ATR and body-trailing analysis

`atr_trailing_analysis.py` tests every five-minute wickless candle as an independent trade using the underlying one-minute bars. It calculates causal five-minute Wilder ATR(14), learns ATR quintile boundaries from the development period, and applies those fixed boundaries to the later holdout period. Longs stop at the signal low, shorts stop at the signal high, and the stop begins trailing the best price by one signal body after reaching one body of profit. Survivors are closed at 15:45 Chicago.

```powershell
python atr_trailing_analysis.py `
  --input data/glbx-mdp3-20100606-20260730.ohlcv-1m.csv `
  --output-dir results/atr14_body_trailing_w4_2024_2026 `
  --analysis-start 2024-01-01 `
  --development-end 2025-12-31 `
  --analysis-end 2026-07-30 `
  --wick-ticks 4 `
  --atr-length 14
```

The output includes trade-level results, locked ATR boundaries, range/overall summaries, monthly and session summaries, session-cluster confidence intervals, continuous ATR correlations, the roll schedule, and session-quality diagnostics. ATR resets when the selected highest-volume contract changes so artificial non-back-adjusted roll gaps do not contaminate the volatility measure.

## Time-of-day relative-volume analysis

`relative_volume_analysis.py` enriches the same independent body-trailing trades with a causal, time-of-day-adjusted RVOL measure. Signal volume is divided by the average volume of the identical session-aligned five-minute bucket over the previous 20 completed sessions. The current session is excluded from its own baseline.

```powershell
python relative_volume_analysis.py `
  --input data/glbx-mdp3-20100606-20260730.ohlcv-1m.csv `
  --input-trades results/atr14_body_trailing_w4_2024_2026/atr_trailing_trades.csv `
  --output-dir results/rvol20_body_trailing_w4_2024_2026 `
  --analysis-start 2024-01-01 `
  --development-end 2025-12-31 `
  --analysis-end 2026-07-30 `
  --volume-lookback-sessions 20
```

RVOL quintile boundaries are learned from 2024-2025 and applied unchanged to 2026. Outputs include enriched trades, locked boundaries, aggregate/monthly/yearly/session results, session-cluster intervals, continuous correlations, roll schedules, and data-quality audits.

## Body/ATR and RVOL interaction

`body_atr_rvol_interaction.py` crosses locked signal-body/ATR quintiles with the already locked time-of-day RVOL quintiles. It generates separate 5x5 grids for observation count, average, median, trimmed mean, and profit factor for longs and shorts in development and holdout periods. It also produces monthly, yearly, session-cluster, repeated-candidate, and continuous interaction-regression diagnostics.

```powershell
python body_atr_rvol_interaction.py `
  --input-trades results/rvol20_body_trailing_w4_2024_2026/rvol_trailing_trades.csv `
  --output-dir results/body_atr_rvol_interaction_w4_2024_2026 `
  --analysis-start 2024-01-01 `
  --development-end 2025-12-31 `
  --analysis-end 2026-07-30 `
  --rvol-boundaries 0.4742041712 0.6830348902 0.9186746988 1.3093821015
```

## Locked B1_R3 untouched-period validation

`locked_candidate_validation.py` runs the long B1_R3 rule selected by the
2024-2026 interaction study on untouched 2010-2023 data. The defaults preserve
the locked body/ATR and RVOL boundaries. ATR and the exact time-of-day RVOL20
baseline are updated causally; the current session never enters its own volume
baseline.

```powershell
python locked_candidate_validation.py `
  --input data/glbx-mdp3-20100606-20260730.ohlcv-1m.csv `
  --output-dir results/locked_B1_R3_validation_2010_2023 `
  --analysis-start 2010-06-07 `
  --analysis-end 2023-12-31
```

The run writes signal-level trades, monthly/yearly/session summaries, a
selection funnel, session-quality audit, roll schedule, and exact run config.
Use a new output directory unless intentionally rerunning with `--overwrite`.

## Running a test

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

Every research-changing input is explicit. Example:

```powershell
py wickless_backtest.py `
  --input data/glbx-mdp3-20100606-20260730.ohlcv-1m.csv `
  --output-dir results/example_n2_h30 `
  --start 2026-01-01 `
  --end 2026-03-31 `
  --timeframes 1 2 5 15 60 `
  --wick-ticks 1 `
  --pivot-bars 2 `
  --horizon-bars 30 `
  --test-name "N2 pivots, 30-bar horizon" `
  --change-note "Initial parameter test"
```

Required test parameters are the date range, wick threshold, pivot width,
horizon, test name, input, and output directory. This prevents an accidental
silent default from becoming part of the research.

## Outputs

- `signals.csv`: one row per signal, including MFE, MAE, mark-to-market P&L,
  pivot counts, successful structures before the first breach, first relevant
  pivot, and boundary behavior.
- `pivots.csv`: the complete pivot path associated with each signal, including
  pivot and confirmation times and moves from entry, the previous pivot, and
  the wickless boundary.
- `summary.csv`: averages, standard deviations, rates, and counts by timeframe
  and direction.
- `robust_summary.csv`: medians, trimmed means, profit factors, percentiles, and
  excursion comparisons by timeframe and direction.
- `monthly_summary.csv`, `session_summary.csv`, and `session_block_summary.csv`:
  stability and session-cluster diagnostics.
- `wick_summary.csv` and `body_quartile_summary.csv`: exact-wick and body-size
  diagnostics.
- `session_quality.csv`: audit of complete and excluded partial sessions.
- `roll_schedule.csv`: auditable session-to-contract selection.
- `run_config.json`: exact machine-readable inputs.
- Root-level `backtest_result.md`: append-only test methodology, changes,
  parameters, and results.

Existing result files are protected from accidental replacement. Use a new
output directory for each test, or pass `--overwrite` intentionally.

Daily contract volumes are cached under `results/.cache` (or the parent of the
chosen output directory) and automatically invalidated when the input file or
session definition changes.

## Correctness tests

```powershell
py -m unittest discover -s tests -v
```

## Causal pivot-confirmation follow-up

`pivot_confirmation_backtest.py` waits for the first relevant pivot after a
wickless signal. It trades only if that first pivot is a higher low for longs or
lower high for shorts, and enters at the close of the bar that completes the
right-side confirmation. The confirmation bar's movement is excluded.
It reports both one observation per originating wickless candle and a
deduplicated view with one observation per actual confirmation entry time.

```powershell
py pivot_confirmation_backtest.py `
  --input data/glbx-mdp3-20100606-20260730.ohlcv-1m.csv `
  --output-dir results/confirmation_2024_2025_n2_wait10 `
  --start 2024-01-01 --end 2025-12-31 `
  --timeframes 1 2 5 --wick-ticks 1 --pivot-bars 2 `
  --confirmation-wait-bars 10 --horizons 5 10 20 `
  --test-name "Causal pivot confirmation 2024-2025"
```

## Five-minute bars 1-5 markout

`five_minute_markout.py` records every qualifying five-minute signal and the
exact next 1, 2, 3, 4, and 5 five-minute bars. It includes cumulative movement
from entry, each individual bar's close movement, and cumulative MFE/MAE.
When the maximum wick is an integer, it also creates cumulative threshold
summaries for every definition from zero through that maximum (for example,
`<=0`, `<=1`, ... `<=8` ticks) without rerunning the source data.

`time_section_analysis.py` post-processes an existing markout file into
session-aligned time sections, including aggregate, monthly, and session-block
stability results. It also writes yearly splits and a compact stability table
with signal-level confidence intervals and positive-month breadth.

`higher_timeframe_alignment.py` compares each five-minute signal with the live
direction of its session-aligned 1-hour, 2-hour, 4-hour, and daily candle. It
uses only the higher-timeframe open and the signal close known at entry, and
reports with-direction, against-direction, and neutral observations separately.

`ema_distance_analysis.py` studies long wickless signals inside a live red
four-hour candle. It calculates causal live EMA50 and 50-bar close-standard-
deviation distance on 5m, 15m, 1h, 2h, and 4h bars, including incomplete-bar
updates, trend state, z-score bands, correlations, and multi-timeframe agreement.

`wickless_red4h_ema_strategy.pine` is a Pine Script v6 visual strategy for the
selected follow-up rule: five-minute long wickless candles with wick `<=4`, a
live red four-hour candle, and a live four-hour EMA50 z-score from -2 to 0. It
enters on the signal close, exits on the exact second subsequent bar close, and
shows live EMA bands plus a multi-timeframe context table.
