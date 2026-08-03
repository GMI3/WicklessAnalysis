# Wickless candle backtest results

This file is append-only. Each run records its parameters, code-change notes, and results.

## Methodology

- Entry is the wickless candle close; dojis are ignored.
- Green wick: `open - low <= wick_ticks × 0.25`.
- Red wick: `high - open <= wick_ticks × 0.25`.
- Pivot highs/lows are strict extrema versus N bars on both sides; tied extrema are not pivots.
- Pivots are descriptive measurements, not exits. MFE, MAE, and horizon-close P&L are also reported.
- Costs, slippage, stops, and targets are excluded.

## Smoke test - N2, H10, one-tick wick

Run time: `2026-07-31T10:44:37-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\smoke_2026-07-27_30`
- `start`: `2026-07-27`
- `end`: `2026-07-30`
- `timeframes`: `(1, 2, 5, 15, 60)`
- `wick_ticks`: `1.0`
- `pivot_bars`: `2`
- `horizon_bars`: `10`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Smoke test - N2, H10, one-tick wick`

### Changes for this test

- Initial implementation and real-data validation

### Contract construction

The series is not back-adjusted. The initial contract is the highest-volume contract in the first available session. Thereafter, it rolls forward only, effective the next session, when the next quarterly NQ contract's completed session volume exceeds the current contract's.

### Results

| timeframe_minutes | direction | signal_count | profitable_count | losing_count | breakeven_count | profitable_rate | no_relevant_pivot_rate | censored_rate | forced_close_rate | first_relevant_pivot_favorable_rate | average_pnl_ticks | stddev_pnl_ticks | average_mfe_ticks | stddev_mfe_ticks | average_mae_ticks | stddev_mae_ticks | average_pivot_high_count | stddev_pivot_high_count | average_pivot_low_count | stddev_pivot_low_count | average_structure_success_count | stddev_structure_success_count | average_boundary_breach_count | stddev_boundary_breach_count | average_bars_measured | stddev_bars_measured |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | long | 298 | 139 | 157 | 2 | 0.4664 | 0.1342 | 0.0101 | 0.0101 | 0.2829 | -8.5537 | 143.5397 | 93.3792 | 93.3924 | 101.0470 | 98.9822 | 1.3859 | 0.7062 | 1.1577 | 0.6492 | 0.3289 | 0.5669 | 0.8289 | 0.7425 | 9.9664 | 0.4694 |
| 1 | short | 384 | 182 | 202 | 0 | 0.4740 | 0.1536 | 0.0078 | 0.0078 | 0.2954 | -10.4297 | 138.9854 | 96.3516 | 91.1503 | 101.1172 | 105.0396 | 1.1562 | 0.6782 | 1.3385 | 0.6997 | 0.3333 | 0.5480 | 0.8229 | 0.7568 | 9.9635 | 0.4375 |
| 2 | long | 98 | 49 | 49 | 0 | 0.5000 | 0.1327 | 0.0102 | 0.0102 | 0.2824 | -1.4490 | 203.6823 | 139.4898 | 154.2551 | 136.9286 | 116.4743 | 1.3367 | 0.7276 | 1.1939 | 0.6493 | 0.3163 | 0.5268 | 0.8776 | 0.7595 | 9.9898 | 0.1005 |
| 2 | short | 130 | 64 | 66 | 0 | 0.4923 | 0.1462 | 0.0154 | 0.0154 | 0.2432 | 10.0769 | 230.6059 | 154.6462 | 189.1586 | 139.0385 | 127.5047 | 1.1308 | 0.6838 | 1.2923 | 0.7488 | 0.2923 | 0.5181 | 0.8385 | 0.7317 | 9.9231 | 0.7191 |
| 5 | long | 25 | 15 | 10 | 0 | 0.6000 | 0.2000 | 0.0800 | 0.0800 | 0.4000 | 2.9600 | 258.2239 | 215.7600 | 129.7605 | 197.9600 | 234.9333 | 1.6800 | 0.8818 | 1.1200 | 0.7111 | 0.5600 | 0.7526 | 0.5600 | 0.6375 | 9.6000 | 1.4697 |
| 5 | short | 29 | 15 | 14 | 0 | 0.5172 | 0.0345 | 0.0690 | 0.0690 | 0.2857 | 48.8966 | 405.8702 | 313.5862 | 298.0034 | 249.1034 | 189.0272 | 1.2759 | 0.5811 | 1.3103 | 0.6999 | 0.4138 | 0.5582 | 0.8621 | 0.6810 | 9.9310 | 0.2534 |
| 15 | long | 6 | 3 | 3 | 0 | 0.5000 | 0.1667 | 0.1667 | 0.1667 | 0.6000 | 244.5000 | 875.5004 | 710.3333 | 632.0959 | 356.8333 | 295.0392 | 0.8333 | 0.6872 | 1.0000 | 0.5774 | 0.6667 | 0.7454 | 0.3333 | 0.4714 | 9.3333 | 1.4907 |
| 15 | short | 3 | 2 | 1 | 0 | 0.6667 | 0.3333 | 0.0000 | 0.0000 | 0.5000 | 8.0000 | 629.6306 | 486.0000 | 272.4200 | 630.3333 | 746.6219 | 0.6667 | 0.4714 | 1.3333 | 0.4714 | 0.3333 | 0.4714 | 0.3333 | 0.4714 | 10.0000 | 0.0000 |
| 60 | long | 2 | 2 | 0 | 0 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 320.5000 | 185.5000 | 770.5000 | 210.5000 | 397.0000 | 59.0000 | 1.0000 | 0.0000 | 1.5000 | 0.5000 | 1.5000 | 0.5000 | 0.0000 | 0.0000 | 10.0000 | 0.0000 |
| 60 | short | 1 | 1 | 0 | 0 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 612.0000 | 0.0000 | 1405.0000 | 0.0000 | 389.0000 | 0.0000 | 2.0000 | 0.0000 | 2.0000 | 0.0000 | 1.0000 | 0.0000 | 1.0000 | 0.0000 | 10.0000 | 0.0000 |

### Output files

- `signals.csv`: one row per wickless signal.
- `pivots.csv`: every pivot associated with every signal.
- `summary.csv`: aggregate results by timeframe and direction.
- `run_config.json`: machine-readable parameters.

## Validation - N2, H10, one-tick wick

Run time: `2026-07-31T10:47:04-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\validation_2026-07-27_30`
- `start`: `2026-07-27`
- `end`: `2026-07-30`
- `timeframes`: `(1, 2, 5, 15, 60)`
- `wick_ticks`: `1.0`
- `pivot_bars`: `2`
- `horizon_bars`: `10`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Validation - N2, H10, one-tick wick`
- `overwrite`: `False`

### Changes for this test

- Added session-aligned buckets, pre-breach structure counts, and overwrite protection

### Contract construction

The series is not back-adjusted. The initial contract is the highest-volume contract in the first available session. Thereafter, it rolls forward only, effective the next session, when the next quarterly NQ contract's completed session volume exceeds the current contract's.

### Results

| timeframe_minutes | direction | signal_count | profitable_count | losing_count | breakeven_count | profitable_rate | no_relevant_pivot_rate | censored_rate | forced_close_rate | first_relevant_pivot_favorable_rate | average_pnl_ticks | stddev_pnl_ticks | average_mfe_ticks | stddev_mfe_ticks | average_mae_ticks | stddev_mae_ticks | average_pivot_high_count | stddev_pivot_high_count | average_pivot_low_count | stddev_pivot_low_count | average_structure_success_count | stddev_structure_success_count | average_structure_success_before_first_breach_count | stddev_structure_success_before_first_breach_count | average_boundary_breach_count | stddev_boundary_breach_count | average_bars_measured | stddev_bars_measured |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | long | 298 | 139 | 157 | 2 | 0.4664 | 0.1342 | 0.0000 | 0.0101 | 0.2829 | -8.5537 | 143.5397 | 93.3792 | 93.3924 | 101.0470 | 98.9822 | 1.3859 | 0.7062 | 1.1577 | 0.6492 | 0.3289 | 0.5669 | 0.2919 | 0.5544 | 0.8289 | 0.7425 | 9.9664 | 0.4694 |
| 1 | short | 384 | 182 | 202 | 0 | 0.4740 | 0.1536 | 0.0000 | 0.0078 | 0.2954 | -10.4297 | 138.9854 | 96.3516 | 91.1503 | 101.1172 | 105.0396 | 1.1562 | 0.6782 | 1.3385 | 0.6997 | 0.3333 | 0.5480 | 0.2891 | 0.5326 | 0.8229 | 0.7568 | 9.9635 | 0.4375 |
| 2 | long | 98 | 49 | 49 | 0 | 0.5000 | 0.1327 | 0.0000 | 0.0102 | 0.2824 | -1.4490 | 203.6823 | 139.4898 | 154.2551 | 136.9286 | 116.4743 | 1.3367 | 0.7276 | 1.1939 | 0.6493 | 0.3163 | 0.5268 | 0.2755 | 0.5107 | 0.8776 | 0.7595 | 9.9898 | 0.1005 |
| 2 | short | 130 | 64 | 66 | 0 | 0.4923 | 0.1462 | 0.0000 | 0.0154 | 0.2432 | 10.0769 | 230.6059 | 154.6462 | 189.1586 | 139.0385 | 127.5047 | 1.1308 | 0.6838 | 1.2923 | 0.7488 | 0.2923 | 0.5181 | 0.2308 | 0.4729 | 0.8385 | 0.7317 | 9.9231 | 0.7191 |
| 5 | long | 25 | 15 | 10 | 0 | 0.6000 | 0.2000 | 0.0400 | 0.0800 | 0.4000 | 2.9600 | 258.2239 | 215.7600 | 129.7605 | 197.9600 | 234.9333 | 1.6800 | 0.8818 | 1.1200 | 0.7111 | 0.5600 | 0.7526 | 0.4800 | 0.7547 | 0.5600 | 0.6375 | 9.6000 | 1.4697 |
| 5 | short | 29 | 15 | 14 | 0 | 0.5172 | 0.0345 | 0.0000 | 0.0690 | 0.2857 | 48.8966 | 405.8702 | 313.5862 | 298.0034 | 249.1034 | 189.0272 | 1.2759 | 0.5811 | 1.3103 | 0.6999 | 0.4138 | 0.5582 | 0.3103 | 0.5320 | 0.8621 | 0.6810 | 9.9310 | 0.2534 |
| 15 | long | 6 | 3 | 3 | 0 | 0.5000 | 0.1667 | 0.1667 | 0.1667 | 0.6000 | 244.5000 | 875.5004 | 710.3333 | 632.0959 | 356.8333 | 295.0392 | 0.8333 | 0.6872 | 1.0000 | 0.5774 | 0.6667 | 0.7454 | 0.6667 | 0.7454 | 0.3333 | 0.4714 | 9.3333 | 1.4907 |
| 15 | short | 3 | 2 | 1 | 0 | 0.6667 | 0.3333 | 0.0000 | 0.0000 | 0.5000 | 8.0000 | 629.6306 | 486.0000 | 272.4200 | 630.3333 | 746.6219 | 0.6667 | 0.4714 | 1.3333 | 0.4714 | 0.3333 | 0.4714 | 0.3333 | 0.4714 | 0.3333 | 0.4714 | 10.0000 | 0.0000 |
| 60 | long | 2 | 2 | 0 | 0 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 320.5000 | 185.5000 | 770.5000 | 210.5000 | 397.0000 | 59.0000 | 1.0000 | 0.0000 | 1.5000 | 0.5000 | 1.5000 | 0.5000 | 1.5000 | 0.5000 | 0.0000 | 0.0000 | 10.0000 | 0.0000 |
| 60 | short | 1 | 1 | 0 | 0 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 612.0000 | 0.0000 | 1405.0000 | 0.0000 | 389.0000 | 0.0000 | 2.0000 | 0.0000 | 2.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 10.0000 | 0.0000 |

### Output files

- `signals.csv`: one row per wickless signal.
- `pivots.csv`: every pivot associated with every signal.
- `summary.csv`: aggregate results by timeframe and direction.
- `run_config.json`: machine-readable parameters.

## Baseline 2024-2025 - N2, H10, one-tick wick

Run time: `2026-07-31T11:08:08-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\baseline_2024_2025_n2_h10_w1`
- `start`: `2024-01-01`
- `end`: `2025-12-31`
- `timeframes`: `(1, 2, 5)`
- `wick_ticks`: `1.0`
- `pivot_bars`: `2`
- `horizon_bars`: `10`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Baseline 2024-2025 - N2, H10, one-tick wick`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Expanded unchanged validation logic to two complete calendar years
- Added incomplete-session exclusion and robust monthly/session/wick/body diagnostics

### Contract construction

The series is not back-adjusted. The initial contract is the highest-volume contract in the first available session. Thereafter, it rolls forward only, effective the next session, when the next quarterly NQ contract's completed session volume exceeds the current contract's.

### Results

| timeframe_minutes | direction | signal_count | profitable_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | stddev_pnl_ticks | profit_factor | pnl_10th_percentile_ticks | pnl_90th_percentile_ticks | average_mfe_ticks | median_mfe_ticks | average_mae_ticks | median_mae_ticks | mfe_greater_than_mae_rate | average_successes_before_first_breach | any_boundary_breach_rate | no_relevant_pivot_rate | forced_close_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | long | 105078 | 52315 | 0.4979 | 0.1208 | 0.0000 | 0.5412 | 57.5326 | 1.0072 | -49.0000 | 50.0000 | 33.9307 | 21.0000 | 35.0476 | 21.0000 | 0.4911 | 0.2605 | 0.6148 | 0.1765 | 0.0089 |
| 1 | short | 101482 | 47803 | 0.4710 | -0.2410 | -1.0000 | -1.2394 | 57.2470 | 0.9860 | -50.0000 | 50.0000 | 36.3955 | 21.0000 | 34.2447 | 22.0000 | 0.4869 | 0.2476 | 0.6197 | 0.1820 | 0.0087 |
| 2 | long | 38791 | 19585 | 0.5049 | 0.1711 | 1.0000 | 0.9881 | 83.7501 | 1.0072 | -69.0000 | 71.0000 | 48.2024 | 30.0000 | 50.3355 | 30.0000 | 0.4973 | 0.2715 | 0.6144 | 0.1684 | 0.0169 |
| 2 | short | 35417 | 16654 | 0.4702 | -0.9805 | -2.0000 | -2.4664 | 82.0020 | 0.9607 | -71.0000 | 70.0000 | 52.4009 | 30.0000 | 49.1764 | 31.0000 | 0.4878 | 0.2570 | 0.6209 | 0.1737 | 0.0172 |
| 5 | long | 9565 | 4970 | 0.5196 | 1.5502 | 3.0000 | 3.5480 | 129.3831 | 1.0401 | -110.0000 | 118.0000 | 79.6861 | 49.0000 | 82.6456 | 48.0000 | 0.5015 | 0.2952 | 0.6015 | 0.1645 | 0.0273 |
| 5 | short | 8937 | 4136 | 0.4628 | -1.8602 | -5.0000 | -4.9962 | 141.0146 | 0.9558 | -118.0000 | 117.0000 | 88.1240 | 49.0000 | 80.5586 | 49.0000 | 0.4911 | 0.2562 | 0.6169 | 0.1761 | 0.0358 |

### Output files

- `signals.csv`: one row per wickless signal.
- `pivots.csv`: every pivot associated with every signal.
- `summary.csv` and `robust_summary.csv`: aggregate results by timeframe and direction.
- `monthly_summary.csv`, `session_summary.csv`, and `session_block_summary.csv`: stability diagnostics.
- `wick_summary.csv` and `body_quartile_summary.csv`: signal-strength diagnostics.
- `session_quality.csv`: included/excluded session audit.
- `run_config.json`: machine-readable parameters.

## Causal pivot confirmation 2024-2025 - N2 wait10

Run time: `2026-07-31T11:17:57-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\confirmation_2024_2025_n2_wait10_w1`
- `start`: `2024-01-01`
- `end`: `2025-12-31`
- `timeframes`: `(1, 2, 5)`
- `wick_ticks`: `1.0`
- `pivot_bars`: `2`
- `confirmation_wait_bars`: `10`
- `horizons`: `(5, 10, 20)`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Causal pivot confirmation 2024-2025 - N2 wait10`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Changed entry from wickless close to the first favorable pivot confirmation close
- Measured separate 5-, 10-, and 20-bar post-confirmation horizons without stops, targets, or costs

### Causal entry rule

For each wickless signal, inspect the first relevant pivot center within the configured wait. Trade only when that first pivot is a higher low for longs or lower high for shorts. Entry is the close of the bar that supplies the final right-side confirmation; movement on that bar is excluded.

### Results

| horizon_bars_requested | timeframe_minutes | direction | trade_count | profitable_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | stddev_pnl_ticks | profit_factor | average_mfe_ticks | median_mfe_ticks | average_mae_ticks | median_mae_ticks | mfe_greater_than_mae_rate | forced_close_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 1 | long | 23262 | 11597 | 0.4985 | 0.3884 | 0.0000 | 0.4115 | 41.3849 | 1.0325 | 24.8781 | 15.0000 | 24.8673 | 15.0000 | 0.4913 | 0.0032 |
| 5 | 1 | short | 21230 | 9996 | 0.4708 | -0.2404 | -1.0000 | -1.0154 | 44.7188 | 0.9822 | 28.0383 | 16.0000 | 26.4122 | 17.0000 | 0.4874 | 0.0030 |
| 5 | 2 | long | 8884 | 4481 | 0.5044 | 0.8505 | 1.0000 | 0.7313 | 68.3035 | 1.0515 | 34.8960 | 21.0000 | 34.4770 | 20.0000 | 0.5026 | 0.0083 |
| 5 | 2 | short | 7646 | 3632 | 0.4750 | 0.3015 | -1.0000 | -0.5608 | 65.5951 | 1.0159 | 41.3640 | 24.0000 | 36.8139 | 23.0000 | 0.4949 | 0.0072 |
| 5 | 5 | long | 2361 | 1172 | 0.4964 | 2.4299 | 0.0000 | 1.1032 | 86.0900 | 1.0950 | 56.8996 | 36.0000 | 55.8945 | 35.0000 | 0.4892 | 0.0136 |
| 5 | 5 | short | 1944 | 919 | 0.4727 | 2.2778 | -3.0000 | -2.1298 | 116.9683 | 1.0697 | 71.6471 | 37.0000 | 62.2191 | 39.0000 | 0.5010 | 0.0093 |
| 10 | 1 | long | 23262 | 11492 | 0.4940 | 0.1441 | 0.0000 | 0.4557 | 58.5449 | 1.0083 | 35.6937 | 22.0000 | 36.1558 | 22.0000 | 0.4957 | 0.0067 |
| 10 | 1 | short | 21230 | 9915 | 0.4670 | -0.5897 | -2.0000 | -2.0455 | 62.4432 | 0.9689 | 40.0108 | 23.0000 | 37.2530 | 23.0000 | 0.4897 | 0.0078 |
| 10 | 2 | long | 8884 | 4611 | 0.5190 | 2.6565 | 3.0000 | 1.9693 | 95.8954 | 1.1140 | 50.6001 | 31.0000 | 49.3811 | 30.0000 | 0.5062 | 0.0151 |
| 10 | 2 | short | 7646 | 3592 | 0.4698 | 0.5700 | -2.0000 | -1.6535 | 88.5366 | 1.0215 | 59.0084 | 34.0000 | 52.7229 | 34.0000 | 0.4969 | 0.0156 |
| 10 | 5 | long | 2361 | 1195 | 0.5061 | 1.9068 | 2.0000 | 1.0270 | 132.9275 | 1.0487 | 82.4905 | 50.0000 | 83.7086 | 50.0000 | 0.4981 | 0.0250 |
| 10 | 5 | short | 1944 | 877 | 0.4511 | -0.3508 | -8.0000 | -5.7879 | 162.0686 | 0.9928 | 104.1662 | 56.0000 | 90.6682 | 56.0000 | 0.4861 | 0.0180 |
| 20 | 1 | long | 23262 | 11698 | 0.5029 | 1.1060 | 1.0000 | 1.2153 | 86.0406 | 1.0446 | 51.5244 | 32.0000 | 52.1690 | 31.0000 | 0.5001 | 0.0154 |
| 20 | 1 | short | 21230 | 9920 | 0.4673 | -0.4697 | -3.0000 | -2.9711 | 90.2155 | 0.9828 | 57.7055 | 33.0000 | 53.3964 | 34.0000 | 0.4909 | 0.0172 |
| 20 | 2 | long | 8884 | 4638 | 0.5221 | 2.5493 | 4.0000 | 2.8379 | 126.0443 | 1.0743 | 72.3377 | 45.5000 | 72.9706 | 43.0000 | 0.5106 | 0.0239 |
| 20 | 2 | short | 7646 | 3562 | 0.4659 | -1.4457 | -4.0000 | -3.6773 | 132.9604 | 0.9643 | 84.8160 | 48.0000 | 77.2221 | 49.0000 | 0.4891 | 0.0256 |
| 20 | 5 | long | 2361 | 1249 | 0.5290 | 2.4680 | 6.0000 | 5.2800 | 197.9285 | 1.0425 | 118.7925 | 74.0000 | 126.1576 | 75.0000 | 0.4989 | 0.0462 |
| 20 | 5 | short | 1944 | 869 | 0.4470 | 1.3122 | -12.0000 | -11.7346 | 236.1152 | 1.0197 | 150.9475 | 84.0000 | 127.5756 | 82.0000 | 0.4974 | 0.0401 |

### Output files

Outputs are under `results\confirmation_2024_2025_n2_wait10_w1`.

### Post-run interpretation and validation

- The unchanged wickless-close baseline did not establish a directional edge. Long averages were near zero; shorts were negative. Every session-block 95% interval included zero.
- The large favorable-pivot relationship seen when classifying the original entry was retrospective. Once entry moved to the actual confirmation-bar close and that bar's movement was excluded, most of the apparent advantage disappeared.
- Multiple wickless candles can map to the same pivot confirmation. `confirmation_unique_entry_summary.csv` and `confirmation_unique_entry_session_block_summary.csv` therefore provide the tradable, deduplicated view.
- The best remaining candidate was the 2-minute long at a 10-bar horizon: 6,492 unique entries, 51.4% profitable, +2.465 average ticks, +2 median ticks, +1.650 trimmed-average ticks, and 1.099 profit factor before costs.
- On a session-weighted basis that candidate averaged +1.499 ticks per session mean, with 51.8% positive sessions and a 95% normal interval of -1.751 to +4.749 ticks. This is a candidate for out-of-sample testing, not a confirmed edge.
- The 2-minute long 20-bar result was also mildly positive, but its session-block interval was wider. Short-side confirmation results were generally negative or non-robust.
- All 517 requested sessions were complete. Candidate counts, trade counts, pivot-confirmation ordering, force-close timestamps, and nonnegative excursion fields reconciled successfully.
- Recommended next step: lock the 2-minute long, N=2, one-tick-or-less wick, 10-bar confirmation wait, and 10-bar post-confirmation horizon; then run it once on untouched 2026 data. Add realistic costs only after reviewing the gross out-of-sample result, while preserving both gross and net figures.

## Five-minute wickless markout bars 1-5 - 2024-2025

Run time: `2026-07-31T16:01:15-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\five_minute_markout_2024_2025_w1`
- `start`: `2024-01-01`
- `end`: `2025-12-31`
- `wick_ticks`: `1.0`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Five-minute wickless markout bars 1-5 - 2024-2025`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Measured every five-minute wickless candle at exact 1-, 2-, 3-, 4-, and 5-bar horizons
- Added both cumulative and individual-bar movement plus cumulative MFE and MAE

### Measurement

Entry is the five-minute wickless candle close. Horizons 1-5 are exact subsequent five-minute bars; a horizon is excluded when it would cross 15:45 or a source bar is missing. Positive directional movement means price rose for longs or fell for shorts. Entry-candle movement is excluded.

### Results

| horizon_bars | horizon_minutes | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | long | 9565 | 4727 | 0.4942 | 0.3970 | 0.0000 | 0.4108 | 37.8252 | 1.0345 | 0.0992 | 0.0000 | 0.3970 | 0.0000 | 24.1589 | 14.0000 | 23.6718 | 14.0000 | 0.4906 |
| 1 | 5 | short | 8937 | 4150 | 0.4644 | 0.4932 | -1.0000 | -0.8344 | 44.6657 | 1.0392 | -0.1233 | 0.2500 | 0.4932 | -1.0000 | 27.1525 | 15.0000 | 24.7768 | 15.0000 | 0.4827 |
| 2 | 10 | long | 9518 | 4788 | 0.5030 | 1.3219 | 1.0000 | 0.8745 | 56.0548 | 1.0816 | 0.3305 | 0.2500 | 0.8991 | 0.0000 | 34.6839 | 21.0000 | 34.0578 | 20.0000 | 0.4965 |
| 2 | 10 | short | 8893 | 4168 | 0.4687 | 0.1844 | -2.0000 | -1.0142 | 63.4004 | 1.0102 | -0.0461 | 0.5000 | -0.3495 | -1.0000 | 38.7709 | 22.0000 | 35.5604 | 22.0000 | 0.4893 |
| 3 | 15 | long | 9491 | 4821 | 0.5080 | 1.3924 | 1.0000 | 1.2548 | 67.2487 | 1.0698 | 0.3481 | 0.2500 | 0.0539 | 0.0000 | 42.9458 | 26.0000 | 42.3177 | 25.0000 | 0.5021 |
| 3 | 15 | short | 8846 | 4140 | 0.4680 | -0.6066 | -2.0000 | -2.0997 | 76.0843 | 0.9728 | 0.1517 | 0.5000 | -0.8199 | -1.0000 | 47.5778 | 27.0000 | 43.8527 | 26.5000 | 0.4895 |
| 4 | 20 | long | 9450 | 4818 | 0.5098 | 1.4142 | 2.0000 | 1.4864 | 80.3921 | 1.0596 | 0.3535 | 0.5000 | -0.0197 | 0.0000 | 49.8803 | 31.0000 | 49.7379 | 29.0000 | 0.5043 |
| 4 | 20 | short | 8800 | 4110 | 0.4670 | -0.6828 | -3.0000 | -2.4834 | 90.0052 | 0.9738 | 0.1707 | 0.7500 | -0.0690 | -1.0000 | 55.1749 | 31.0000 | 51.0808 | 31.0000 | 0.4908 |
| 5 | 25 | long | 9408 | 4815 | 0.5118 | 1.4247 | 2.0000 | 1.8791 | 90.4166 | 1.0531 | 0.3562 | 0.5000 | 0.1259 | 0.0000 | 55.9940 | 34.0000 | 56.3441 | 33.0000 | 0.5038 |
| 5 | 25 | short | 8767 | 4150 | 0.4734 | -0.2501 | -2.0000 | -2.5393 | 100.3015 | 0.9914 | 0.0625 | 0.5000 | 0.4074 | 0.0000 | 62.3480 | 35.0000 | 57.1246 | 35.0000 | 0.4957 |

### Output files

Outputs are under `results\five_minute_markout_2024_2025_w1`.

### Post-run interpretation and validation

- The study included 18,506 five-minute wickless signals across 517 complete sessions and produced 91,675 exact horizon rows.
- Long average directional close movement was +0.397, +1.322, +1.392, +1.414, and +1.425 ticks after bars 1-5. The medians were 0, +1, +1, +2, and +2 ticks.
- The individual long bars contributed +0.397, +0.899, +0.054, -0.020, and +0.126 average ticks. Most of the observed long continuation therefore occurred in the first two bars and then flattened.
- Short average directional close movement was +0.493, +0.184, -0.607, -0.683, and -0.250 ticks after bars 1-5. The medians were -1, -2, -2, -3, and -2 ticks.
- The individual short bars contributed +0.493, -0.349, -0.820, -0.069, and +0.407 average ticks. The positive first-bar mean coexisted with a negative median, indicating that relatively large favorable tail moves—not a majority continuation rate—created the average.
- Long average cumulative MFE/MAE grew from 24.159/23.672 ticks after one bar to 55.994/56.344 ticks after five. Short MFE/MAE grew from 27.153/24.777 to 62.348/57.125 ticks.
- Every long and short session-block 95% interval included zero at every horizon. These values describe average price behavior but do not establish a statistically reliable standalone entry edge.
- Counts, direction adjustments, OHLC relationships, exact five-minute spacing, 15:45 cutoff enforcement, and nonnegative MFE/MAE fields all reconciled successfully.

## Five-minute wickless markout bars 1-5 - 2026 holdout

Run time: `2026-08-01T12:29:15-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\five_minute_markout_2026_w1`
- `start`: `2026-01-01`
- `end`: `2026-07-30`
- `wick_ticks`: `1.0`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Five-minute wickless markout bars 1-5 - 2026 holdout`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Applied the locked 2024-2025 five-minute markout specification to untouched 2026 data
- Excluded the incomplete final source session automatically

### Measurement

Entry is the five-minute wickless candle close. Horizons 1-5 are exact subsequent five-minute bars; a horizon is excluded when it would cross 15:45 or a source bar is missing. Positive directional movement means price rose for longs or fell for shorts. Entry-candle movement is excluded.

### Results

| horizon_bars | horizon_minutes | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | long | 1914 | 984 | 0.5141 | 1.9890 | 1.5000 | 1.9171 | 67.9498 | 1.1018 | 0.4973 | 0.3750 | 1.9890 | 1.5000 | 44.0946 | 29.0000 | 40.3046 | 26.0000 | 0.5246 |
| 1 | 5 | short | 1756 | 843 | 0.4801 | 0.2523 | -1.0000 | -0.6757 | 71.8809 | 1.0108 | -0.0631 | 0.2500 | 0.2523 | -1.0000 | 49.1350 | 32.0000 | 46.3986 | 31.0000 | 0.5000 |
| 2 | 10 | long | 1906 | 979 | 0.5136 | 1.4066 | 3.0000 | 1.7169 | 90.4904 | 1.0499 | 0.3517 | 0.7500 | -0.6364 | -1.0000 | 60.9402 | 41.0000 | 58.9601 | 39.0000 | 0.5079 |
| 2 | 10 | short | 1751 | 848 | 0.4843 | -1.5563 | -2.0000 | -3.0892 | 98.2071 | 0.9541 | 0.3891 | 0.5000 | -1.8361 | -3.0000 | 69.6436 | 44.0000 | 67.8487 | 45.0000 | 0.4974 |
| 3 | 15 | long | 1897 | 959 | 0.5055 | -0.0279 | 1.0000 | 0.9223 | 116.1040 | 0.9992 | -0.0070 | 0.2500 | -1.3405 | 0.0000 | 74.5293 | 52.0000 | 73.6911 | 49.0000 | 0.5129 |
| 3 | 15 | short | 1741 | 824 | 0.4733 | -1.8064 | -4.0000 | -3.1464 | 116.9536 | 0.9564 | 0.4516 | 1.0000 | -0.1654 | -1.0000 | 85.1781 | 55.0000 | 82.6324 | 57.0000 | 0.4848 |
| 4 | 20 | long | 1891 | 955 | 0.5050 | 0.1856 | 2.0000 | 1.0912 | 133.6309 | 1.0044 | 0.0464 | 0.5000 | 0.2004 | 0.0000 | 85.8139 | 59.0000 | 86.6795 | 57.0000 | 0.5108 |
| 4 | 20 | short | 1734 | 845 | 0.4873 | -5.5098 | -2.0000 | -4.0022 | 158.8444 | 0.8915 | 1.3775 | 0.5000 | -3.8316 | 0.0000 | 98.0075 | 65.0000 | 98.6309 | 65.0000 | 0.4867 |
| 5 | 25 | long | 1885 | 968 | 0.5135 | 2.1533 | 3.0000 | 3.4652 | 156.9213 | 1.0466 | 0.5383 | 0.7500 | 2.0186 | 1.0000 | 97.5645 | 68.0000 | 97.6477 | 64.0000 | 0.5141 |
| 5 | 25 | short | 1724 | 821 | 0.4762 | -4.5046 | -6.0000 | -5.3594 | 181.8988 | 0.9208 | 1.1262 | 1.5000 | 0.9252 | -1.0000 | 111.5435 | 74.0000 | 110.4240 | 72.0000 | 0.4861 |

### Output files

Outputs are under `results\five_minute_markout_2026_w1`.

### Post-run holdout interpretation and validation

- The 2026 holdout included 149 complete sessions, 3,670 five-minute wickless signals, and 18,199 exact horizon rows. The partial July 30 session ending at 13:39 Chicago time was excluded.
- Long average directional close movement after bars 1-5 was +1.989, +1.407, -0.028, +0.186, and +2.153 ticks. Medians were +1.5, +3, +1, +2, and +3 ticks.
- The individual long bars contributed +1.989, -0.636, -1.341, +0.200, and +2.019 average ticks. Unlike 2024-2025, the path did not plateau after bar two: it weakened through bar three and recovered in bar five.
- Short average directional close movement after bars 1-5 was +0.252, -1.556, -1.806, -5.510, and -4.505 ticks. Medians were -1, -2, -4, -2, and -6 ticks.
- The individual short bars contributed +0.252, -1.836, -0.165, -3.832, and +0.925 average ticks. The earlier short weakness replicated and was materially worse by bars four and five.
- Long profitable rates were 51.4%, 51.4%, 50.6%, 50.5%, and 51.4%. Short profitable rates remained below 50% at every horizon.
- Absolute excursions were substantially larger than in 2024-2025. At five bars, long MFE/MAE was 97.564/97.648 ticks and short MFE/MAE was 111.544/110.424 ticks, consistent with a higher-volatility holdout environment.
- Every session-block 95% interval still included zero. The holdout supports a mild long-versus-short asymmetry but does not establish a statistically reliable standalone edge.
- Horizon counts, direction adjustments, exact five-minute timing, the 15:45 cutoff, complete-session filtering, and MFE/MAE fields all reconciled successfully.

## Five-minute cumulative wick threshold sweep 0-8 - 2024-2025

Run time: `2026-08-01T12:50:47-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\five_minute_wick_sweep_2024_2025_0_8`
- `start`: `2024-01-01`
- `end`: `2025-12-31`
- `wick_ticks`: `8.0`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Five-minute cumulative wick threshold sweep 0-8 - 2024-2025`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Expanded the maximum wick from one to eight ticks on the development period only
- Added exact-wick and cumulative <=0 through <=8 threshold summaries for bars 1-5

### Measurement

Entry is the five-minute wickless candle close. Horizons 1-5 are exact subsequent five-minute bars; a horizon is excluded when it would cross 15:45 or a source bar is missing. Positive directional movement means price rose for longs or fell for shorts. Entry-candle movement is excluded.

### Results

| horizon_bars | horizon_minutes | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | long | 31778 | 15701 | 0.4941 | 0.2310 | 0.0000 | 0.3527 | 37.1707 | 1.0202 | 0.0578 | 0.0000 | 0.2310 | 0.0000 | 23.6565 | 15.0000 | 23.6852 | 15.0000 | 0.4922 |
| 1 | 5 | short | 30856 | 14469 | 0.4689 | 0.0167 | -1.0000 | -0.8420 | 42.5002 | 1.0013 | -0.0042 | 0.2500 | 0.0167 | -1.0000 | 26.6212 | 15.0000 | 24.7321 | 16.0000 | 0.4856 |
| 2 | 10 | long | 31600 | 15859 | 0.5019 | 0.7018 | 1.0000 | 0.8214 | 54.5204 | 1.0429 | 0.1754 | 0.2500 | 0.4679 | 0.0000 | 34.0266 | 21.0000 | 34.3431 | 21.0000 | 0.4975 |
| 2 | 10 | short | 30714 | 14445 | 0.4703 | 0.0357 | -2.0000 | -1.2130 | 62.2146 | 1.0020 | -0.0089 | 0.5000 | 0.0024 | -1.0000 | 38.3526 | 22.0000 | 35.4640 | 22.0000 | 0.4894 |
| 3 | 15 | long | 31456 | 15927 | 0.5063 | 1.0021 | 1.0000 | 1.2458 | 67.2536 | 1.0496 | 0.2505 | 0.2500 | 0.3014 | 0.0000 | 42.1689 | 27.0000 | 42.6215 | 26.0000 | 0.5013 |
| 3 | 15 | short | 30553 | 14343 | 0.4694 | -0.3343 | -2.0000 | -1.9550 | 78.1294 | 0.9851 | 0.0836 | 0.5000 | -0.3726 | -1.0000 | 47.4301 | 27.0000 | 43.7741 | 28.0000 | 0.4904 |
| 4 | 20 | long | 31306 | 16011 | 0.5114 | 1.2418 | 2.0000 | 1.7624 | 78.6202 | 1.0528 | 0.3105 | 0.5000 | 0.2247 | 1.0000 | 49.0218 | 31.0000 | 49.9311 | 30.0000 | 0.5035 |
| 4 | 20 | short | 30404 | 14262 | 0.4691 | -0.6024 | -3.0000 | -2.3987 | 89.8971 | 0.9770 | 0.1506 | 0.7500 | -0.2709 | -1.0000 | 55.2176 | 32.0000 | 51.0378 | 32.0000 | 0.4915 |
| 5 | 25 | long | 31143 | 15926 | 0.5114 | 1.2939 | 2.0000 | 2.2052 | 88.4176 | 1.0488 | 0.3235 | 0.5000 | 0.0979 | 1.0000 | 55.1246 | 35.0000 | 56.5230 | 34.0000 | 0.5047 |
| 5 | 25 | short | 30263 | 14246 | 0.4707 | -0.7898 | -3.0000 | -2.8201 | 101.8934 | 0.9733 | 0.1975 | 0.7500 | -0.1907 | -1.0000 | 62.2626 | 36.0000 | 57.5275 | 36.0000 | 0.4922 |

### Output files

Outputs are under `results\five_minute_wick_sweep_2024_2025_0_8`.

### Post-run threshold-sweep interpretation and validation

- This development-only sweep contained 62,647 five-minute signals and 310,073 exact horizon rows across 517 complete 2024-2025 sessions. Thresholds 2-8 were not inspected on 2026.
- The cumulative thresholds are nested: `<=0`, `<=1`, through `<=8`. Exact-wick bucket counts reconcile exactly to the incremental observation added at each threshold.
- For longs, `<=4` ticks was the most consistent threshold across all five horizons: it had the highest average performance across horizons, the best average profit factor, and an average 17.6 of 24 positive months across the five horizons.
- At the primary two-bar horizon, long `<=4` produced 20,163 observations, 50.3% profitable, +1.128 average ticks, +1 median tick, +0.959 trimmed-average ticks, and 1.072 profit factor. Twenty of 24 months had positive means.
- Its session-weighted two-bar result averaged +1.211 ticks with 55.9% positive sessions and a nominal 95% interval of +0.010 to +2.413 ticks. The lower bound is only barely positive and does not account for examining nine thresholds and five horizons, so this remains a development candidate rather than proof.
- Strict `<=0` and `<=1` definitions had slightly higher raw two-bar long averages (+1.345 and +1.322 ticks), but `<=4` was more stable across months, sessions, and horizons and provided more than twice the strict-zero sample.
- Exact four-tick long candles added +1.506 average ticks at two bars, while exact five-tick candles averaged -0.103 and exact eight-tick candles averaged -1.000. Thresholds above four therefore diluted the long result.
- A short `<=2` one-bar cell had a positive mean and nominal session interval, but only 47.1% were profitable, its median was -1 tick, and its trimmed mean was -0.601 ticks. That result was favorable-tail-driven and was not selected as a reliable isolating rule.
- All nested counts, exact buckets, maximum-threshold totals, complete-session flags, and horizon summaries reconciled successfully.
- Recommended next locked test: five-minute longs, wick `<=4` ticks, enter at the signal close, evaluate the exact two-bar close, and apply that unchanged rule to 2026 once.

## Five-minute wickless <=4, two-bar outcome by two-hour section - 2024-2025

Run time: `2026-08-01T13:04:42-05:00`

### Configuration

- `input_markouts`: `results\five_minute_wick_sweep_2024_2025_0_8\five_minute_markouts.csv`
- `output_dir`: `results\five_minute_time_sections_2024_2025_w4_h2`
- `maximum_wick_ticks`: `4.0`
- `horizon_bars`: `2`
- `section_minutes`: `120`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `session_end`: `16:00`
- `test_name`: `Five-minute wickless <=4, two-bar outcome by two-hour section - 2024-2025`
- `overwrite`: `False`

### Changes for this test

- Locked wick threshold at <=4 ticks and two-bar horizon
- Segmented entry times into session-aligned two-hour blocks without inspecting 2026

### Measurement

Signals are assigned by entry time to session-aligned sections beginning at 17:00 Chicago time. The last 15:00-16:00 section is shorter because the futures session ends at 16:00 and entries are capped earlier.

### Results

| section_order | time_section | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 17:00-19:00 | long | 2392 | 1227 | 0.5130 | 1.3963 | 1.0000 | 1.3480 | 38.0715 | 1.1169 | 0.3491 | 0.2500 | 0.4398 | 1.0000 | 27.0481 | 18.0000 | 25.0936 | 16.0000 | 0.5146 |
| 0 | 17:00-19:00 | short | 2074 | 988 | 0.4764 | 0.4566 | -1.0000 | -0.0572 | 38.2826 | 1.0374 | -0.1142 | 0.2500 | -0.4773 | -1.0000 | 29.1798 | 18.0000 | 25.8443 | 17.0000 | 0.5072 |
| 1 | 19:00-21:00 | long | 2313 | 1160 | 0.5015 | 2.0242 | 1.0000 | 1.1043 | 40.3751 | 1.1695 | 0.5061 | 0.2500 | 1.6853 | 1.0000 | 27.5690 | 18.0000 | 26.0722 | 17.0000 | 0.5006 |
| 1 | 19:00-21:00 | short | 2140 | 964 | 0.4505 | -1.2266 | -3.0000 | -1.9141 | 40.3528 | 0.9098 | 0.3067 | 0.7500 | -0.1463 | 0.0000 | 27.7771 | 17.0000 | 26.5556 | 19.0000 | 0.4724 |
| 2 | 21:00-23:00 | long | 2776 | 1353 | 0.4874 | -0.0418 | 0.0000 | -0.0059 | 28.4426 | 0.9956 | -0.0104 | 0.0000 | -0.0155 | 0.0000 | 19.4420 | 13.0000 | 19.8480 | 14.0000 | 0.4809 |
| 2 | 21:00-23:00 | short | 2722 | 1308 | 0.4805 | 0.1914 | 0.0000 | -0.3108 | 29.2377 | 1.0199 | -0.0479 | 0.0000 | -0.2043 | 0.0000 | 21.3817 | 14.0000 | 19.5121 | 14.0000 | 0.4978 |
| 3 | 23:00-01:00 | long | 2849 | 1423 | 0.4995 | 0.8680 | 0.0000 | 0.7637 | 33.0967 | 1.0865 | 0.2170 | 0.0000 | 0.4731 | 1.0000 | 21.2618 | 14.0000 | 20.8350 | 14.0000 | 0.4963 |
| 3 | 23:00-01:00 | short | 2720 | 1276 | 0.4691 | 1.2930 | -1.0000 | -0.2307 | 34.0621 | 1.1282 | -0.3233 | 0.2500 | 0.4500 | 0.0000 | 23.6938 | 14.0000 | 20.3158 | 15.0000 | 0.4849 |
| 4 | 01:00-03:00 | long | 1886 | 934 | 0.4952 | 0.3987 | 0.0000 | 0.7457 | 47.3065 | 1.0246 | 0.0997 | 0.0000 | 0.1888 | 1.0000 | 32.9687 | 24.0000 | 33.3600 | 24.0000 | 0.4857 |
| 4 | 01:00-03:00 | short | 1825 | 888 | 0.4866 | -1.0866 | -1.0000 | -0.8309 | 57.7877 | 0.9405 | 0.2716 | 0.2500 | -1.0942 | -1.0000 | 36.5047 | 25.0000 | 34.8729 | 25.0000 | 0.5030 |
| 5 | 03:00-05:00 | long | 1737 | 863 | 0.4968 | -1.3316 | 0.0000 | -0.7074 | 47.0065 | 0.9199 | -0.3329 | 0.0000 | -1.2476 | -1.0000 | 31.4082 | 22.0000 | 33.1739 | 24.0000 | 0.4813 |
| 5 | 03:00-05:00 | short | 1778 | 854 | 0.4803 | 0.8870 | -1.0000 | -0.6510 | 48.9064 | 1.0537 | -0.2217 | 0.2500 | -0.7728 | -1.0000 | 36.6637 | 24.0000 | 32.4573 | 24.0000 | 0.4848 |
| 6 | 05:00-07:00 | long | 1824 | 917 | 0.5027 | 1.0943 | 1.0000 | 1.0199 | 45.0225 | 1.0714 | 0.2736 | 0.2500 | 0.4868 | -1.0000 | 32.7944 | 23.0000 | 31.7050 | 23.0000 | 0.5049 |
| 6 | 05:00-07:00 | short | 1758 | 799 | 0.4545 | -1.4516 | -3.0000 | -2.3956 | 50.2928 | 0.9168 | 0.3629 | 0.7500 | -0.5068 | -1.0000 | 34.4226 | 24.0000 | 33.5438 | 25.0000 | 0.4937 |
| 7 | 07:00-09:00 | long | 1156 | 592 | 0.5121 | 0.9524 | 2.0000 | 2.1598 | 86.0857 | 1.0352 | 0.2381 | 0.5000 | -0.3901 | 2.0000 | 55.5355 | 35.0000 | 56.6860 | 36.0000 | 0.5061 |
| 7 | 07:00-09:00 | short | 1290 | 629 | 0.4876 | 2.8721 | -2.0000 | 1.1521 | 109.7659 | 1.0889 | -0.7180 | 0.5000 | 0.4357 | -1.0000 | 69.4264 | 41.0000 | 61.8550 | 38.0000 | 0.5054 |
| 8 | 09:00-11:00 | long | 778 | 446 | 0.5733 | 9.9049 | 13.0000 | 10.6859 | 109.5444 | 1.3028 | 2.4762 | 3.2500 | 6.3342 | 6.0000 | 76.2314 | 57.0000 | 71.7005 | 48.0000 | 0.5386 |
| 8 | 09:00-11:00 | short | 673 | 335 | 0.4978 | 6.0282 | 0.0000 | 2.5269 | 114.6379 | 1.1572 | -1.5071 | 0.0000 | -1.4517 | -7.0000 | 93.5438 | 62.0000 | 76.2912 | 57.0000 | 0.5305 |
| 9 | 11:00-13:00 | long | 999 | 502 | 0.5025 | -0.4935 | 1.0000 | 0.2310 | 76.8786 | 0.9820 | -0.1234 | 0.2500 | -0.4384 | 0.0000 | 55.6517 | 41.0000 | 58.3604 | 41.0000 | 0.5045 |
| 9 | 11:00-13:00 | short | 927 | 421 | 0.4542 | 0.2201 | -4.0000 | -3.2678 | 96.2638 | 1.0069 | -0.0550 | 1.0000 | 0.1812 | -1.0000 | 68.2967 | 44.0000 | 62.7994 | 46.0000 | 0.5016 |
| 10 | 13:00-15:00 | long | 927 | 464 | 0.5005 | 2.0550 | 1.0000 | 2.0888 | 94.3553 | 1.0679 | 0.5138 | 0.2500 | 3.4035 | 1.0000 | 62.6775 | 44.0000 | 64.1953 | 45.0000 | 0.4757 |
| 10 | 13:00-15:00 | short | 920 | 428 | 0.4652 | -0.0478 | -5.0000 | -3.6345 | 97.0988 | 0.9985 | 0.0120 | 1.2500 | 1.7141 | 0.0000 | 66.2674 | 42.0000 | 63.9533 | 47.5000 | 0.4620 |
| 11 | 15:00-16:00 | long | 526 | 255 | 0.4848 | 3.2471 | -0.5000 | 0.7085 | 63.6560 | 1.2292 | 0.8118 | -0.1250 | 5.8650 | 1.0000 | 34.1673 | 17.0000 | 33.1160 | 17.0000 | 0.4772 |
| 11 | 15:00-16:00 | short | 588 | 277 | 0.4711 | -2.0714 | -2.0000 | -2.7055 | 59.4897 | 0.8792 | 0.5179 | 0.5000 | 0.8469 | 0.0000 | 33.6888 | 19.0000 | 34.4762 | 21.0000 | 0.4558 |

### Post-run time-section interpretation and validation

- The selected set contains 39,578 exact two-bar markouts: 20,163 longs and 19,415 shorts. All are from 2024-2025, all have wick size `<=4` ticks, and no duplicate signal/direction/horizon rows were found. Aggregate block counts reconcile exactly to the selected markouts.
- The strongest raw long block was 09:00-11:00: 778 signals, 57.3% profitable, +9.905 average ticks, +13 median ticks, +10.686 10%-trimmed average ticks, and 1.303 profit factor. It was positive in 18 of 24 months and averaged +5.385 ticks in 2024 and +15.608 in 2025.
- The most stable long block across months was 19:00-21:00: 2,313 signals, 50.2% profitable, +2.024 average ticks, +1 median tick, +1.104 trimmed-average ticks, and 1.169 profit factor. It was positive in 19 of 24 months and averaged +0.783 ticks in 2024 and +3.891 in 2025.
- The nominal signal-level 95% intervals were +2.202 to +17.607 ticks for 09:00-11:00 longs and +0.378 to +3.670 for 19:00-21:00 longs. These intervals treat signals as independent and therefore overstate precision when several signals occur in one session.
- Equal-session diagnostics were less decisive. For 09:00-11:00 longs, 57.5% of 388 sessions were positive and the equal-session mean was +9.129 ticks, but its interval was -1.411 to +19.669. For 19:00-21:00 longs, 48.5% of 503 sessions were positive and the equal-session mean was +0.796 ticks with an interval of -1.672 to +3.265.
- The 09:00-11:00 short result was exploratory: +6.028 average ticks and +2.527 trimmed-average ticks, but only 49.8% profitable, a zero median, 15 of 24 positive months, and a wide signal-level interval that crossed zero. The 23:00-01:00 short mean was +1.293 ticks, but its -1 median and -0.231 trimmed mean indicate favorable-tail dependence.
- Clear weak blocks included 03:00-05:00 longs (-1.332 average ticks, 0.920 profit factor) and 19:00-21:00, 05:00-07:00, and 15:00-16:00 shorts (negative averages and profit factors below one).
- Because 24 direction/time cells were inspected and signals overlap, neither promising long window is proof of an edge. The clean next holdout is to lock both candidates before examining 2026: treat 19:00-21:00 as the consistency candidate and 09:00-11:00 as the stronger but more volatile candidate.
- The last 15:00-16:00 block is only one hour and has fewer valid entries because the exact ten-minute measurement must finish before the 15:45 force-close boundary.
- Yearly, monthly, equal-session, and compact stability summaries were saved with the raw selected markouts. Sixteen automated correctness tests pass.

## Five-minute wickless <=4 markout bars 1-5 - 2026 holdout

Run time: `2026-08-01T13:13:20-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `output_dir`: `results\five_minute_markout_2026_w4`
- `start`: `2026-01-01`
- `end`: `2026-07-30`
- `wick_ticks`: `4.0`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `force_close`: `15:45`
- `session_end`: `16:00`
- `chunk_size`: `500000`
- `test_name`: `Five-minute wickless <=4 markout bars 1-5 - 2026 holdout`
- `overwrite`: `False`
- `include_incomplete_sessions`: `False`

### Changes for this test

- Applied the locked <=4-tick wick definition to the untouched 2026 holdout
- Kept entry-at-close, exact horizons, session rules, and contract selection unchanged
- Excluded the incomplete final source session automatically

### Measurement

Entry is the five-minute wickless candle close. Horizons 1-5 are exact subsequent five-minute bars; a horizon is excluded when it would cross 15:45 or a source bar is missing. Positive directional movement means price rose for longs or fell for shorts. Entry-candle movement is excluded.

### Results

| horizon_bars | horizon_minutes | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5 | long | 3627 | 1867 | 0.5148 | 2.0309 | 2.0000 | 2.0127 | 64.0539 | 1.1065 | 0.5077 | 0.5000 | 2.0309 | 2.0000 | 43.3441 | 29.0000 | 39.3537 | 25.0000 | 0.5214 |
| 1 | 5 | short | 3511 | 1727 | 0.4919 | 0.5762 | 0.0000 | -0.1606 | 67.7580 | 1.0263 | -0.1440 | 0.0000 | 0.5762 | 0.0000 | 47.2917 | 31.0000 | 43.7081 | 29.0000 | 0.5084 |
| 2 | 10 | long | 3608 | 1853 | 0.5136 | 2.1721 | 2.5000 | 1.7368 | 89.2078 | 1.0783 | 0.5430 | 0.6250 | 0.0851 | 0.0000 | 60.8800 | 41.0000 | 57.7453 | 38.0000 | 0.5186 |
| 2 | 10 | short | 3499 | 1704 | 0.4870 | -0.2106 | -1.0000 | -1.5352 | 93.5554 | 0.9933 | 0.0527 | 0.2500 | -0.8014 | -2.0000 | 67.0169 | 43.0000 | 63.0669 | 43.0000 | 0.5033 |
| 3 | 15 | long | 3588 | 1846 | 0.5145 | 3.0036 | 3.0000 | 2.7274 | 110.5193 | 1.0878 | 0.7509 | 0.7500 | 0.8077 | 1.0000 | 74.6299 | 51.0000 | 71.6614 | 47.0000 | 0.5178 |
| 3 | 15 | short | 3480 | 1662 | 0.4776 | -2.2135 | -3.0000 | -3.0460 | 113.3518 | 0.9450 | 0.5534 | 0.7500 | -1.9945 | -2.0000 | 82.4098 | 54.0000 | 78.2997 | 53.0000 | 0.4922 |
| 4 | 20 | long | 3573 | 1843 | 0.5158 | 3.3871 | 3.0000 | 3.3396 | 127.9211 | 1.0847 | 0.8468 | 0.7500 | 0.4299 | 0.0000 | 86.1758 | 59.0000 | 83.8427 | 56.0000 | 0.5150 |
| 4 | 20 | short | 3462 | 1658 | 0.4789 | -5.5817 | -4.0000 | -5.4141 | 145.8018 | 0.8857 | 1.3954 | 1.0000 | -3.3460 | -2.0000 | 95.3140 | 63.0000 | 93.6057 | 63.0000 | 0.4945 |
| 5 | 25 | long | 3555 | 1856 | 0.5221 | 4.3814 | 5.0000 | 4.6074 | 146.2122 | 1.0989 | 1.0954 | 1.2500 | 0.9015 | 1.0000 | 97.0110 | 68.0000 | 94.1724 | 62.0000 | 0.5165 |
| 5 | 25 | short | 3441 | 1618 | 0.4702 | -4.5048 | -8.0000 | -5.4359 | 166.3930 | 0.9178 | 1.1262 | 2.0000 | 1.0259 | -1.0000 | 108.2209 | 71.0000 | 105.1572 | 70.0000 | 0.4908 |

### Output files

Outputs are under `results\five_minute_markout_2026_w4`.

## Five-minute wickless <=4, two-bar outcome by two-hour section - 2026 holdout

Run time: `2026-08-01T13:13:37-05:00`

### Configuration

- `input_markouts`: `results\five_minute_markout_2026_w4\five_minute_markouts.csv`
- `output_dir`: `results\five_minute_time_sections_2026_w4_h2`
- `maximum_wick_ticks`: `4.0`
- `horizon_bars`: `2`
- `section_minutes`: `120`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `session_end`: `16:00`
- `test_name`: `Five-minute wickless <=4, two-bar outcome by two-hour section - 2026 holdout`
- `overwrite`: `False`

### Changes for this test

- Applied the two preselected development windows and all unchanged time sections to 2026
- No 2026-based threshold, horizon, or time-window retuning

### Measurement

Signals are assigned by entry time to session-aligned sections beginning at 17:00 Chicago time. The last 15:00-16:00 section is shorter because the futures session ends at 16:00 and entries are capped earlier.

### Results

| section_order | time_section | direction | observation_count | profitable_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | stddev_directional_cumulative_close_ticks | profit_factor | average_raw_price_move_points | median_raw_price_move_points | average_individual_bar_directional_ticks | median_individual_bar_directional_ticks | average_cumulative_mfe_ticks | median_cumulative_mfe_ticks | average_cumulative_mae_ticks | median_cumulative_mae_ticks | mfe_greater_than_mae_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 17:00-19:00 | long | 376 | 206 | 0.5479 | 7.6835 | 7.0000 | 6.3146 | 81.6737 | 1.3410 | 1.9209 | 1.7500 | 2.5612 | -1.0000 | 57.9601 | 41.5000 | 47.7048 | 32.5000 | 0.5452 |
| 0 | 17:00-19:00 | short | 314 | 157 | 0.5000 | 0.2548 | 0.5000 | -1.1746 | 75.0908 | 1.0096 | -0.0637 | -0.1250 | -2.4140 | -2.0000 | 58.6720 | 39.5000 | 54.0701 | 40.5000 | 0.4745 |
| 1 | 19:00-21:00 | long | 363 | 200 | 0.5510 | 6.9146 | 8.0000 | 3.6117 | 82.2308 | 1.3011 | 1.7287 | 2.0000 | 0.6860 | 1.0000 | 59.4766 | 42.0000 | 51.6556 | 34.0000 | 0.5537 |
| 1 | 19:00-21:00 | short | 293 | 140 | 0.4778 | -4.7918 | -3.0000 | -5.2638 | 96.8350 | 0.8623 | 1.1980 | 0.7500 | -2.3413 | -5.0000 | 65.1399 | 42.0000 | 66.4881 | 45.0000 | 0.4881 |
| 2 | 21:00-23:00 | long | 435 | 214 | 0.4920 | -2.2230 | 0.0000 | -1.8252 | 54.4326 | 0.8920 | -0.5557 | 0.0000 | -0.8460 | -2.0000 | 38.3655 | 27.0000 | 41.1195 | 29.0000 | 0.4943 |
| 2 | 21:00-23:00 | short | 411 | 208 | 0.5061 | -0.5401 | 1.0000 | -0.6565 | 62.5662 | 0.9745 | 0.1350 | -0.2500 | 2.2676 | 2.0000 | 42.8443 | 30.0000 | 44.4964 | 32.0000 | 0.4842 |
| 3 | 23:00-01:00 | long | 469 | 245 | 0.5224 | 3.2516 | 2.0000 | 3.3899 | 55.6980 | 1.1808 | 0.8129 | 0.5000 | 1.9957 | 3.0000 | 42.4435 | 31.0000 | 38.8252 | 26.0000 | 0.5245 |
| 3 | 23:00-01:00 | short | 481 | 245 | 0.5094 | 0.4324 | 2.0000 | 1.4338 | 68.1667 | 1.0183 | -0.1081 | -0.5000 | -2.8087 | -2.0000 | 49.9480 | 33.0000 | 45.0624 | 30.0000 | 0.5489 |
| 4 | 01:00-03:00 | long | 352 | 191 | 0.5426 | 5.5795 | 7.0000 | 5.9752 | 73.8224 | 1.2286 | 1.3949 | 1.7500 | -3.2131 | 0.5000 | 60.1705 | 48.0000 | 50.3750 | 37.0000 | 0.5710 |
| 4 | 01:00-03:00 | short | 358 | 166 | 0.4637 | -4.4721 | -4.0000 | -4.2257 | 81.1037 | 0.8620 | 1.1180 | 1.0000 | -3.7514 | -7.0000 | 59.0251 | 40.0000 | 57.3911 | 39.0000 | 0.5028 |
| 5 | 03:00-05:00 | long | 357 | 186 | 0.5210 | 0.5798 | 5.0000 | -0.0523 | 78.8902 | 1.0201 | 0.1450 | 1.2500 | -2.4258 | 1.0000 | 60.0700 | 43.0000 | 54.8543 | 42.0000 | 0.5098 |
| 5 | 03:00-05:00 | short | 330 | 158 | 0.4788 | 0.0000 | -2.0000 | -0.2992 | 77.9257 | 1.0000 | 0.0000 | 0.5000 | -0.0212 | -1.0000 | 59.5030 | 44.5000 | 56.7242 | 42.0000 | 0.4909 |
| 6 | 05:00-07:00 | long | 369 | 175 | 0.4743 | -7.0705 | -2.0000 | -5.2357 | 69.7853 | 0.7523 | -1.7676 | -0.5000 | -0.3604 | 3.0000 | 48.3225 | 36.0000 | 59.3306 | 45.0000 | 0.4363 |
| 6 | 05:00-07:00 | short | 345 | 155 | 0.4493 | -5.3855 | -8.0000 | -5.2563 | 75.8459 | 0.8180 | 1.3464 | 2.0000 | -2.8609 | -5.0000 | 55.9536 | 39.0000 | 60.1101 | 45.0000 | 0.4551 |
| 7 | 07:00-09:00 | long | 241 | 116 | 0.4813 | 7.5975 | 0.0000 | 4.0466 | 172.1912 | 1.1467 | 1.8994 | 0.0000 | 7.6639 | -3.0000 | 108.1660 | 64.0000 | 103.0913 | 63.0000 | 0.5311 |
| 7 | 07:00-09:00 | short | 246 | 121 | 0.4919 | 7.9228 | -1.0000 | 0.9293 | 135.1378 | 1.1847 | -1.9807 | 0.2500 | -1.0976 | -8.0000 | 108.4065 | 66.5000 | 90.4878 | 58.5000 | 0.5407 |
| 8 | 09:00-11:00 | long | 134 | 60 | 0.4478 | -15.4851 | -4.5000 | -9.1019 | 133.5633 | 0.7345 | -3.8713 | -1.1250 | -18.7388 | -10.0000 | 100.5821 | 86.0000 | 111.2164 | 77.5000 | 0.5075 |
| 8 | 09:00-11:00 | short | 140 | 62 | 0.4429 | 0.5643 | -16.0000 | -5.9643 | 171.3115 | 1.0090 | -0.1411 | 4.0000 | 11.0429 | 5.5000 | 130.6786 | 101.0000 | 131.3929 | 109.0000 | 0.4929 |
| 9 | 11:00-13:00 | long | 226 | 121 | 0.5354 | 4.0221 | 5.0000 | 4.2033 | 87.9420 | 1.1294 | 1.0055 | 1.2500 | 4.8407 | 0.5000 | 77.6814 | 63.5000 | 76.4071 | 55.5000 | 0.5221 |
| 9 | 11:00-13:00 | short | 227 | 118 | 0.5198 | 3.0044 | 3.0000 | 1.6721 | 114.8503 | 1.0719 | -0.7511 | -0.7500 | 6.7048 | 4.0000 | 93.6652 | 71.0000 | 87.6652 | 62.0000 | 0.5066 |
| 10 | 13:00-15:00 | long | 179 | 83 | 0.4637 | 3.2235 | -3.0000 | 1.7793 | 129.2222 | 1.0836 | 0.8059 | -0.7500 | -0.1453 | -5.0000 | 84.8715 | 60.0000 | 77.8939 | 56.0000 | 0.5028 |
| 10 | 13:00-15:00 | short | 235 | 119 | 0.5064 | 2.2553 | 1.0000 | 1.4286 | 120.7617 | 1.0575 | -0.5638 | -0.2500 | -4.3787 | -6.0000 | 93.1745 | 69.0000 | 77.7787 | 57.0000 | 0.5532 |
| 11 | 15:00-16:00 | long | 107 | 56 | 0.5234 | 10.0561 | 3.0000 | 5.0230 | 79.3908 | 1.4801 | 2.5140 | 0.7500 | 2.3645 | 1.0000 | 64.7383 | 36.0000 | 50.4112 | 31.0000 | 0.5234 |
| 11 | 15:00-16:00 | short | 119 | 55 | 0.4622 | 6.8908 | -3.0000 | -1.5464 | 84.4757 | 1.3606 | -1.7227 | 0.7500 | -3.1345 | -3.0000 | 60.1429 | 30.0000 | 45.4874 | 32.0000 | 0.5042 |

### Post-run 2026 holdout interpretation and validation

- This holdout covers 149 complete sessions from 2026-01-02 through 2026-07-29. The incomplete 2026-07-30 source session was excluded under the locked completeness rule.
- The exact two-bar section analysis contains 7,107 markouts: 3,608 longs and 3,499 shorts. Every row has a wick from zero through four ticks, every horizon equals two bars, there are no duplicate signal/direction/horizon rows, and aggregate block counts reconcile exactly.
- The preselected 19:00-21:00 long consistency candidate held up: 363 observations, 55.1% profitable, +6.915 average ticks, +8 median ticks, +3.612 10%-trimmed average ticks, and 1.301 profit factor. Six of seven monthly means were positive. The development comparison was +2.024 average ticks, 50.2% profitable, and 1.169 profit factor.
- The nominal signal-level interval for 19:00-21:00 longs was -1.556 to +15.386 ticks. Across 130 sessions, 56.9% had positive signal means; the equal-session mean was +2.544 ticks and its interval was -10.457 to +15.545. The direction and distribution metrics confirm, but uncertainty and signal clustering prevent a statistical-proof claim.
- The preselected 09:00-11:00 long strength candidate failed: 134 observations, 44.8% profitable, -15.485 average ticks, -4.5 median ticks, -9.102 trimmed-average ticks, and 0.735 profit factor. Only three of seven monthly means were positive. Its development result had been +9.905 average ticks, 57.3% profitable, and 1.303 profit factor.
- For 09:00-11:00 longs, the equal-session mean was -28.104 ticks across 81 sessions, 39.5% of sessions were positive, and the equal-session interval was -55.381 to -0.827 ticks. This is a substantive out-of-sample rejection, not merely a few adverse outliers.
- Other positive 2026 blocks, including 17:00-19:00 and 15:00-16:00 longs, are post-hoc observations from the holdout and must not replace the failed candidate without a new untouched test period.
- No commissions or slippage are included. Sixteen automated correctness tests pass.

## Five-minute wickless <=4, two-bar outcome by live higher-timeframe direction

Run time: `2026-08-01T13:24:32-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `markout_sources`: `('2024-2025=results\\five_minute_wick_sweep_2024_2025_0_8\\five_minute_markouts.csv', '2026=results\\five_minute_markout_2026_w4\\five_minute_markouts.csv')`
- `output_dir`: `results\higher_timeframe_alignment_w4_h2`
- `maximum_wick_ticks`: `4.0`
- `horizon_bars`: `2`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `session_end`: `16:00`
- `timeframes`: `(60, 120, 240)`
- `chunk_size`: `500000`
- `test_name`: `Five-minute wickless <=4, two-bar outcome by live higher-timeframe direction`
- `overwrite`: `False`

### Changes for this test

- Classified every signal against the causal live 1h, 2h, 4h, and daily candle direction
- Kept 2024-2025 development and 2026 holdout results separate
- Aligned all higher-timeframe candles to the 17:00 Chicago futures-session open

### Measurement

Each higher-timeframe candle is aligned to the 17:00 Chicago futures-session open. Direction is measured causally using the higher-timeframe open and the five-minute signal close. The higher-timeframe candle containing the signal is used, including when the signal closes exactly on a higher-timeframe boundary. Equal prices are neutral. Outcomes remain the exact next two five-minute bars.

### With-versus-against results

| analysis_period | higher_timeframe | direction | with_observations | against_observations | with_profitable_rate | against_profitable_rate | with_average_ticks | against_average_ticks | with_minus_against_average_ticks | with_median_ticks | against_median_ticks | with_trimmed_average_ticks | against_trimmed_average_ticks | with_profit_factor | against_profit_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-2025 | 1h | long | 14323 | 5706 | 0.4990 | 0.5128 | 1.0678 | 1.2916 | -0.2238 | 0.0000 | 2.0000 | 0.7778 | 1.4314 | 1.0691 | 1.0776 |
| 2024-2025 | 1h | short | 12522 | 6744 | 0.4669 | 0.4816 | 0.4339 | 0.1638 | 0.2700 | -2.0000 | -1.0000 | -1.3410 | -0.2500 | 1.0238 | 1.0104 |
| 2024-2025 | 2h | long | 13421 | 6630 | 0.4968 | 0.5154 | 0.8853 | 1.6944 | -0.8092 | 0.0000 | 2.0000 | 0.6921 | 1.5771 | 1.0575 | 1.1022 |
| 2024-2025 | 2h | short | 11575 | 7718 | 0.4702 | 0.4745 | 0.4803 | 0.0706 | 0.4096 | -2.0000 | -1.0000 | -1.1744 | -0.6656 | 1.0261 | 1.0044 |
| 2024-2025 | 4h | long | 13062 | 7002 | 0.4957 | 0.5164 | 0.6818 | 2.0838 | -1.4020 | 0.0000 | 2.0000 | 0.5237 | 1.8686 | 1.0444 | 1.1262 |
| 2024-2025 | 4h | short | 10486 | 8831 | 0.4736 | 0.4708 | 0.4893 | 0.0659 | 0.4234 | -2.0000 | -1.0000 | -0.9515 | -0.9747 | 1.0262 | 1.0041 |
| 2024-2025 | daily | long | 12451 | 7670 | 0.4958 | 0.5147 | 0.8823 | 1.5784 | -0.6960 | 0.0000 | 2.0000 | 0.6105 | 1.6136 | 1.0598 | 1.0907 |
| 2024-2025 | daily | short | 9086 | 10289 | 0.4795 | 0.4655 | 1.0514 | -0.3404 | 1.3918 | -1.0000 | -2.0000 | -0.4267 | -1.3581 | 1.0558 | 0.9788 |
| 2026 | 1h | long | 2732 | 871 | 0.5132 | 0.5144 | 2.9224 | -0.2227 | 3.1451 | 3.0000 | 2.0000 | 1.8815 | 1.2769 | 1.1082 | 0.9926 |
| 2026 | 1h | short | 2290 | 1204 | 0.4869 | 0.4884 | -1.1638 | 1.7998 | -2.9636 | -2.0000 | -1.0000 | -2.1174 | -0.3662 | 0.9656 | 1.0670 |
| 2026 | 2h | long | 2551 | 1050 | 0.5131 | 0.5143 | 3.2842 | -0.6495 | 3.9337 | 3.0000 | 2.0000 | 1.9755 | 0.9500 | 1.1243 | 0.9791 |
| 2026 | 2h | short | 2120 | 1372 | 0.4939 | 0.4767 | -0.1066 | -0.4009 | 0.2943 | 0.0000 | -3.0000 | -1.2282 | -2.0619 | 0.9968 | 0.9856 |
| 2026 | 4h | long | 2413 | 1190 | 0.5085 | 0.5235 | 1.0758 | 4.3017 | -3.2258 | 2.0000 | 5.0000 | 1.0440 | 3.0326 | 1.0396 | 1.1483 |
| 2026 | 4h | short | 1971 | 1522 | 0.5008 | 0.4691 | 0.7671 | -1.5026 | 2.2698 | 1.0000 | -4.0000 | -0.3481 | -2.9967 | 1.0232 | 0.9487 |
| 2026 | daily | long | 2344 | 1264 | 0.5158 | 0.5095 | 1.7044 | 3.0396 | -1.3352 | 3.0000 | 2.0000 | 2.1551 | 0.8429 | 1.0669 | 1.0952 |
| 2026 | daily | short | 1581 | 1916 | 0.4921 | 0.4828 | 0.4187 | -0.6962 | 1.1150 | -1.0000 | -2.0000 | -0.6711 | -2.2145 | 1.0118 | 0.9752 |

### Output files

Outputs are under `results\higher_timeframe_alignment_w4_h2`.

### Post-run higher-timeframe interpretation and validation

- The analysis contains 46,685 unique wickless signals: 39,578 from 2024-2025 and 7,107 from 2026. Every signal has exactly four causal context rows, producing 186,740 rows with no duplicate signal/direction/timeframe combinations. All summary counts reconcile, all wicks are zero through four ticks, all outcomes use exactly two bars, and all direction/alignment labels reconcile to the higher-timeframe open and signal close.
- There was no universal benefit from trading with the live higher-timeframe candle. The 1-hour and 2-hour long relationships reversed between 2024-2025 and 2026, and the 1-hour short relationship also reversed.
- The strongest repeated signal-level result was contrarian: long wickless signals while the live 4-hour candle was red. In 2024-2025, the against-4h longs produced 7,002 observations, 51.6% profitable, +2.084 average ticks, +2 median ticks, +1.869 trimmed-average ticks, and 1.126 profit factor, versus +0.682 average ticks and 1.044 profit factor when aligned with a green 4-hour candle.
- The same 4-hour long relationship held in 2026: 1,190 against-direction observations, 52.4% profitable, +4.302 average ticks, +5 median ticks, +3.033 trimmed-average ticks, and 1.148 profit factor, versus +1.076 average ticks and 1.040 profit factor when aligned. Against-direction monthly means were positive in 16 of 24 development months and five of seven 2026 months.
- Paired equal-session differences also favored against-4h longs in both periods, but their confidence intervals crossed zero. The effect is promising and distributionally cleaner than the other alignment comparisons, but it is not statistical proof after examining four higher timeframes and both directions.
- Daily long signals also had higher raw averages against a red daily candle in both periods (+1.578 versus +0.882 ticks in development and +3.040 versus +1.704 in 2026). The 2026 trimmed mean, however, favored aligned longs, so this was less consistent than the 4-hour result.
- Signal-weighted short averages favored alignment with red 4-hour and daily candles in both periods. Their medians and trimmed means were generally negative, while equal-session comparisons sometimes pointed the other way. These short results are affected by favorable tails and signal clustering and are not suitable as a new entry rule.
- The broader pattern was a red higher-timeframe regime rather than trend-following. Combining long and short signals, live red 4-hour candles averaged +1.128 ticks versus +0.433 for green in development and +2.098 versus +0.079 in 2026. Live red daily candles averaged +1.293 versus +0.329 in development and +1.583 versus +0.625 in 2026.
- Recommended locked follow-up: long five-minute wickless signals with wick `<=4` ticks when the live session-aligned 4-hour candle is red, still measured at the exact two-bar close. Because this condition was selected after viewing both periods, it requires a new untouched test such as 2010-2023 or future data. Combining it with the 19:00-21:00 rule would be another new interaction and must be treated the same way.
- Neutral higher-timeframe observations were retained separately and were too sparse to interpret. No commissions or slippage are included. Nineteen automated correctness tests pass.

## Long five-minute wickless <=4 in live red 4h: EMA50 z-score analysis

Run time: `2026-08-01T15:37:03-05:00`

### Configuration

- `input`: `data\glbx-mdp3-20100606-20260730.ohlcv-1m.csv`
- `signal_context`: `results\higher_timeframe_alignment_w4_h2\higher_timeframe_alignment_markouts.csv`
- `output_dir`: `results\ema_distance_long_red4h_w4_h2`
- `maximum_wick_ticks`: `4.0`
- `horizon_bars`: `2`
- `timeframes`: `(5, 15, 60, 120, 240)`
- `ema_length`: `50`
- `standard_deviation_length`: `50`
- `tick_size`: `0.25`
- `timezone`: `America/Chicago`
- `session_start`: `17:00`
- `session_end`: `16:00`
- `warmup_calendar_days`: `180`
- `chunk_size`: `500000`
- `test_name`: `Long five-minute wickless <=4 in live red 4h: EMA50 z-score analysis`
- `overwrite`: `False`

### Changes for this test

- Restricted the signal universe to causal long signals inside a live red four-hour candle
- Added live EMA50, EMA slope, and 50-close standard-deviation distance on 5m, 15m, 1h, 2h, and 4h
- Defined uptrend as price above EMA50 while EMA50 is rising and kept 2024-2025 separate from 2026

### Measurement

The signal universe is long five-minute wickless candles with wick <=4 ticks while the causal live session-aligned four-hour candle is red. At the signal close, the current 5m, 15m, 1h, 2h, and 4h bars update live. EMA50 uses the prior completed EMA plus the current live close. Rolling standard deviation uses the previous 49 completed closes plus the current live close with population variance. Uptrend requires price above the live EMA50 and the live EMA50 above its prior completed value. The outcome remains the exact next two five-minute bars.

### Z-score correlations

| analysis_period | indicator_timeframe | observation_count | average_ema_zscore | pearson_zscore_vs_directional_close_ticks | spearman_zscore_vs_directional_close_ticks | linear_ticks_per_one_zscore |
| --- | --- | --- | --- | --- | --- | --- |
| 2024-2025 | 15m | 7002 | -0.2327 | -0.0199 | -0.0306 | -1.1223 |
| 2024-2025 | 1h | 7002 | 0.0980 | 0.0016 | -0.0140 | 0.0812 |
| 2024-2025 | 2h | 7002 | 0.2417 | -0.0048 | -0.0166 | -0.2441 |
| 2024-2025 | 4h | 7002 | 0.3719 | -0.0084 | -0.0208 | -0.4417 |
| 2024-2025 | 5m | 7002 | -0.3717 | -0.0112 | -0.0216 | -0.7170 |
| 2026 | 15m | 1190 | -0.2284 | -0.0141 | -0.0151 | -1.4167 |
| 2026 | 1h | 1190 | 0.0551 | -0.0255 | -0.0193 | -2.1709 |
| 2026 | 2h | 1190 | 0.1556 | -0.0301 | -0.0257 | -2.5785 |
| 2026 | 4h | 1190 | 0.1479 | -0.0278 | -0.0191 | -2.3549 |
| 2026 | 5m | 1190 | -0.3802 | 0.0133 | -0.0072 | 1.5641 |

### Uptrend versus other states

| analysis_period | indicator_timeframe | trend_state | observation_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | profit_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-2025 | 15m | not_uptrend | 3901 | 0.5329 | 2.7647 | 3.0000 | 3.0397 | 1.1442 |
| 2024-2025 | 15m | uptrend | 3101 | 0.4956 | 1.2273 | 0.0000 | 0.5558 | 1.0933 |
| 2024-2025 | 1h | not_uptrend | 2990 | 0.5237 | 2.3127 | 2.5000 | 2.5443 | 1.1092 |
| 2024-2025 | 1h | uptrend | 4012 | 0.5110 | 1.9133 | 1.0000 | 1.4364 | 1.1468 |
| 2024-2025 | 2h | not_uptrend | 2694 | 0.5137 | 1.7788 | 2.0000 | 1.7430 | 1.0804 |
| 2024-2025 | 2h | uptrend | 4308 | 0.5181 | 2.2746 | 2.0000 | 1.8823 | 1.1750 |
| 2024-2025 | 4h | not_uptrend | 2203 | 0.5129 | 2.5606 | 2.0000 | 2.5099 | 1.1091 |
| 2024-2025 | 4h | uptrend | 4799 | 0.5180 | 1.8650 | 2.0000 | 1.6858 | 1.1400 |
| 2024-2025 | 5m | not_uptrend | 4616 | 0.5240 | 1.9712 | 2.0000 | 2.1930 | 1.1093 |
| 2024-2025 | 5m | uptrend | 2386 | 0.5017 | 2.3018 | 1.0000 | 1.1801 | 1.1696 |
| 2026 | 15m | not_uptrend | 658 | 0.5319 | 7.0866 | 6.0000 | 4.6761 | 1.2070 |
| 2026 | 15m | uptrend | 532 | 0.5132 | 0.8571 | 3.0000 | 1.9648 | 1.0380 |
| 2026 | 1h | not_uptrend | 519 | 0.5164 | 6.3237 | 5.0000 | 4.5060 | 1.1791 |
| 2026 | 1h | uptrend | 671 | 0.5291 | 2.7377 | 5.0000 | 2.8845 | 1.1134 |
| 2026 | 2h | not_uptrend | 498 | 0.5361 | 7.2892 | 6.5000 | 5.5700 | 1.2105 |
| 2026 | 2h | uptrend | 692 | 0.5145 | 2.1517 | 3.0000 | 1.9928 | 1.0862 |
| 2026 | 4h | not_uptrend | 529 | 0.5388 | 8.1947 | 7.0000 | 6.2024 | 1.2505 |
| 2026 | 4h | uptrend | 661 | 0.5113 | 1.1861 | 2.0000 | 1.3951 | 1.0455 |
| 2026 | 5m | not_uptrend | 805 | 0.5155 | 3.4745 | 4.0000 | 2.5349 | 1.1060 |
| 2026 | 5m | uptrend | 385 | 0.5403 | 6.0312 | 6.0000 | 3.8803 | 1.2855 |

### Number of timeframes in uptrend

| analysis_period | uptrend_timeframe_count | observation_count | profitable_rate | average_directional_cumulative_close_ticks | median_directional_cumulative_close_ticks | trimmed_10pct_average_directional_close_ticks | profit_factor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-2025 | 0 | 1395 | 0.5176 | 0.6746 | 2.0000 | 1.7099 | 1.0253 |
| 2024-2025 | 1 | 843 | 0.5433 | 5.5445 | 4.0000 | 4.6563 | 1.3502 |
| 2024-2025 | 2 | 728 | 0.5288 | 4.6113 | 3.0000 | 3.2808 | 1.2775 |
| 2024-2025 | 3 | 1343 | 0.5130 | 0.6843 | 2.0000 | 0.6679 | 1.0427 |
| 2024-2025 | 4 | 1187 | 0.5080 | 1.6192 | 1.0000 | 1.4511 | 1.1355 |
| 2024-2025 | 5 | 1506 | 0.5040 | 1.8446 | 1.0000 | 1.0680 | 1.1606 |
| 2026 | 0 | 317 | 0.5489 | 11.4795 | 13.0000 | 7.7647 | 1.3041 |
| 2026 | 1 | 114 | 0.5175 | -0.7018 | 1.0000 | 2.8696 | 0.9786 |
| 2026 | 2 | 111 | 0.4775 | -0.5045 | -1.0000 | 0.5281 | 0.9821 |
| 2026 | 3 | 214 | 0.4953 | -0.3972 | -1.0000 | -2.6279 | 0.9870 |
| 2026 | 4 | 207 | 0.5217 | 5.6522 | 6.0000 | 4.9760 | 1.2590 |
| 2026 | 5 | 227 | 0.5419 | 2.3392 | 6.0000 | 3.2678 | 1.1150 |

### Output files

Outputs are under `results\ema_distance_long_red4h_w4_h2`.

### Post-run EMA-distance interpretation and validation

- The selected universe contains 8,192 unique long wickless signals inside a causal live red four-hour candle: 7,002 from 2024-2025 and 1,190 from 2026. Every signal has exactly five indicator rows, producing 40,960 rows with no duplicates or missing EMA/std values.
- All live EMA values reconcile to `alpha * signal close + (1 - alpha) * prior completed EMA`, all z-scores reconcile to live distance divided by the 50-close population standard deviation, and all uptrend labels reconcile to price above EMA plus EMA rising. Source and signal closes matched exactly. All wicks are zero through four ticks and every outcome is the exact two-bar result.
- Linear correlation between signed z-score and the next-ten-minute close result was negligible on every timeframe in both periods: all Pearson correlations had absolute value below 0.031. EMA distance is therefore not a monotonic predictor.
- Z-score was negatively correlated with both MFE and MAE on the higher timeframes, generally around -0.17 to -0.24. Signals farther below EMA experienced larger favorable and adverse excursions, indicating a volatility/regime relationship rather than a simple directional relationship.
- The user-defined uptrend filter did not isolate the strongest bounces. Four-hour not-uptrend signals averaged +2.561 ticks versus +1.865 for uptrend in development, and +8.195 versus +1.186 in 2026. Fifteen-minute not-uptrend also outperformed in both periods. The number of timeframes simultaneously in uptrend had no monotonic relationship with performance and was unstable between periods.
- The clearest nonlinear region was a live four-hour z-score from -2 to 0, meaning price was below EMA50 but no more than two standard deviations below it. In development this region produced 2,010 signals, 51.3% profitable, +3.484 average ticks, +2 median ticks, +3.070 trimmed-average ticks, and 1.160 profit factor, versus +1.520 average ticks and 1.106 profit factor outside the region.
- The same four-hour -2 to 0 region strengthened in 2026: 472 signals, 55.3% profitable, +11.475 average ticks, +8 median ticks, +8.566 trimmed-average ticks, and 1.390 profit factor. The 718 signals outside it averaged -0.414 ticks with 0.986 profit factor.
- The four-hour -2 to -1 sub-band was the strongest standard band in both periods: +4.489 average ticks and +4.106 trimmed ticks across 808 development observations, then +22.236 average ticks, +9 median ticks, and +9.459 trimmed ticks across 165 observations in 2026.
- Oversold readings beyond -2 standard deviations were adverse rather than better: four-hour `<-2` signals averaged -7.057 ticks in development and -18.965 in 2026, with profit factors of 0.827 and 0.684. This suggests a moderate pullback/bounce zone followed by a distinct breakdown regime once price exceeds two standard deviations below EMA50.
- A one-hour z-score from -2 to 0 was a secondary repeated relationship: +2.896 ticks versus +1.567 outside during development and +8.041 versus +1.878 in 2026. The two-hour combined band did not improve development results, despite a favorable 2026 result, and was not selected.
- Recommended locked follow-up: long five-minute wickless signal with wick `<=4`, live four-hour candle red, and live four-hour EMA50 z-score `>=-2` and `<0`, still evaluated at the exact two-bar close. This rule was chosen after viewing both periods, so it requires a new untouched test such as 2010-2023. The one-hour band should remain a separately labeled secondary hypothesis rather than being stacked immediately.
- No commissions or slippage are included. Twenty-four automated correctness tests pass.

## Pine visual strategy for the selected red-4H EMA bounce rule

### Changes

- Added `wickless_red4h_ema_strategy.pine` using Pine Script v6.
- Implemented the selected rule: five-minute green wickless candle with lower wick `<=4` ticks, current live four-hour candle red, and live four-hour EMA50 z-score `>=-2` and `<0`.
- Reconstructed live EMA50 from the previous confirmed higher-timeframe EMA plus the current five-minute close.
- Reconstructed the live 50-close population standard deviation from the previous 49 confirmed higher-timeframe closes plus the current close.
- Added causal live context for 5m, 15m, 1h, 2h, and 4h without requesting unoffset future higher-timeframe closes.
- Added independent unique entry IDs so overlapping signals can each exit at their exact second subsequent bar close.
- Added the 15:45 Chicago boundary, visual EMA/deviation bands, accepted/rejected signal markers, alerts, and a live multi-timeframe context table.

### Usage and limitations

- The script requires a standard five-minute candlestick chart and should be used with the electronic futures session.
- TradingView's four-hour boundaries must be verified as 17:00-session aligned.
- Orders use `process_orders_on_close` to reproduce the research fill assumption. This is a backtest convention and does not guarantee a live closing-price fill.
- TradingView's continuous-contract construction can differ from the Python volume-selected, non-back-adjusted series around rolls.
- Pine compilation must be confirmed in TradingView because the local Python workspace has no Pine compiler.

## Pine wickless-low stop and body-sized trailing exit

### Changes

- Added a protective stop at each long signal candle's low.
- The signal body's size is measured from open to close and converted to the symbol's minimum-tick units.
- The trailing stop activates after price advances one complete signal body above the close entry, then trails the highest reached price by one signal body. Its initial trailing level is therefore breakeven when activation first occurs.
- Added three selectable exit modes: body trail only, body trail plus the exact two-bar time exit, and the original exact two-bar exit only.
- Retained unique entry and exit IDs so overlapping wickless signals keep their own signal low, body size, activation distance, and trailing distance, and raised the pyramiding ceiling to avoid suppressing later same-session signals.
- Added entry labels with the stop level, activation price, and trailing distance, plus the body size in the Data Window.
- Enabled TradingView's bar magnifier and retained the 15:45 Chicago force-close.

### Status and limitations

- This is a strategy implementation change, not a completed historical test; performance results must be generated in TradingView Strategy Tester.
- The existing latest-entry guard remains 15:35 Chicago so all three modes compare the same signal universe and the optional exact two-bar exit fits before 15:45.
- Built-in trailing stops are responsive to intrabar updates, but historical fills depend on lower-timeframe bar-magnifier coverage and TradingView broker-emulator assumptions.
- Commission and slippage remain zero. Pine compilation must be confirmed in TradingView because the local workspace has no Pine compiler.

## Pine short addition: 1H green inside 2H and 4H red

### Combination selection

The available causal higher-timeframe markouts were re-grouped into all red/green conjunctions across the live 1h, 2h, 4h, and daily candles. Candidates were required to have at least 500 development observations and 100 observations in 2026, with positive average, 10% trimmed-average, and profit factor above one in both periods. Only two conjunctions passed. The stronger repeated combination was a short wickless signal with the live 1h candle green and both the live 2h and 4h candles red.

| period | observations | profitable rate | average ticks | median ticks | 10% trimmed average ticks | profit factor | positive months |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2024-2025 | 806 | 51.61% | +1.53 | +1.50 | +1.29 | 1.092 | 13/24 |
| 2026 | 151 | 52.98% | +5.36 | +7.00 | +2.59 | 1.181 | 5/7 |

The same-session mean confidence intervals remained wide and crossed zero in both periods. This combination was selected after reviewing both periods, so 2026 is no longer an untouched holdout for this rule. The result is suitable for visual strategy exploration, not confirmation of a durable edge.

### Pine changes

- Added red five-minute wickless shorts with upper wick `<=4` ticks.
- Added causal live candle-color tracking for 1h and 2h alongside the existing live 4h candle.
- A short qualifies only when the live 1h candle is green and the live 2h and 4h candles are red.
- Short entries use the signal high as the initial stop. After a one-body favorable decline, the stop trails the lowest reached price by one signal body, beginning at approximately breakeven.
- Applied the same selectable body-trail, body-trail-plus-two-bar, and exact-two-bar-only modes to both directions.
- Added `Both`, `Long only`, and `Short only` direction controls, short alerts, red entry markers, short exit labels, and upper-wick values in the Data Window.
- The strategy force-closes either long or short exposure at 15:45 Chicago. With both directions enabled, TradingView's net-position model reverses an open position when an opposite signal enters.

### Status

- The Pine source passed local structural checks. Compilation and historical results must be confirmed in TradingView because the workspace has no Pine compiler.
- No commission or slippage is included.


## Five-minute ATR(14) ranges versus wickless body-trailing outcomes

### Test definition

- All green and red five-minute wickless candles with directional wick `<= 4` ticks.
- Each signal is an independent trade entered at its five-minute close; overlapping trades are retained.
- Initial stop is the signal low for longs and signal high for shorts.
- The trail activates after one signal body of favorable movement and trails the best price by one body.
- One-minute source bars determine stops and trailing updates. If original stop and activation occur in the same unactivated minute, the original stop wins.
- Survivors are force-closed at 15:45 Chicago; no commission or slippage is included.
- Causal five-minute Wilder ATR(14) resets at contract rolls to prevent artificial roll gaps from entering ATR.
- Quintile boundaries are learned only from 2024-01-01 through 2025-12-31 and applied unchanged afterward.
- Excluded for unavailable ATR after contract resets: 53; excluded for no post-entry minute data: 8.

### Locked ATR ranges

| atr_bin | lower_atr_ticks_exclusive | upper_atr_ticks_inclusive | lower_atr_points_exclusive | upper_atr_points_inclusive |
| --- | --- | --- | --- | --- |
| Q1 | -inf | 25.3322 | -inf | 6.3331 |
| Q2 | 25.3322 | 34.4572 | 6.3331 | 8.6143 |
| Q3 | 34.4572 | 46.1377 | 8.6143 | 11.5344 |
| Q4 | 46.1377 | 68.5884 | 11.5344 | 17.1471 |
| Q5 | 68.5884 | inf | 17.1471 | inf |

### Signal-level results

| analysis_period | direction | atr_bin | observation_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | profit_factor | trail_activation_rate | average_holding_minutes | average_mfe_ticks | average_mae_ticks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | all | Q1 | 7949 | 0.4809 | 0.3612 | 0.0000 | -1.0816 | 1.0616 | 0.5382 | 8.8561 | 13.7866 | 8.1907 |
| development_2024_2025 | all | Q2 | 7948 | 0.4858 | 0.8854 | 0.0000 | -1.5873 | 1.0969 | 0.5181 | 10.4776 | 22.2864 | 12.7412 |
| development_2024_2025 | all | Q3 | 7948 | 0.4839 | -0.0854 | 0.0000 | -2.8182 | 0.9933 | 0.5091 | 11.5908 | 29.4468 | 17.3035 |
| development_2024_2025 | all | Q4 | 7948 | 0.4936 | 1.4139 | 0.0000 | -3.1869 | 1.0808 | 0.5083 | 12.8335 | 43.2958 | 24.5511 |
| development_2024_2025 | all | Q5 | 7948 | 0.4999 | 2.6800 | 0.0000 | -5.6013 | 1.0760 | 0.4953 | 16.5883 | 87.7110 | 49.9324 |
| development_2024_2025 | long | Q1 | 3991 | 0.4906 | 0.6515 | 0.0000 | -0.8876 | 1.1128 | 0.5455 | 9.5988 | 14.1123 | 8.1468 |
| development_2024_2025 | long | Q2 | 4011 | 0.4837 | 0.8424 | 0.0000 | -1.6756 | 1.0920 | 0.5188 | 11.4440 | 22.2558 | 12.8514 |
| development_2024_2025 | long | Q3 | 4037 | 0.4860 | -0.1484 | 0.0000 | -2.8326 | 0.9881 | 0.5105 | 12.3899 | 28.7946 | 17.0914 |
| development_2024_2025 | long | Q4 | 4102 | 0.5007 | 2.8042 | 1.0000 | -2.3589 | 1.1667 | 0.5154 | 14.0980 | 43.7855 | 23.6814 |
| development_2024_2025 | long | Q5 | 4113 | 0.5152 | 4.6723 | 2.0000 | -3.3063 | 1.1412 | 0.5106 | 18.9485 | 86.4282 | 47.5276 |
| development_2024_2025 | short | Q1 | 3958 | 0.4712 | 0.0685 | 0.0000 | -1.2812 | 1.0115 | 0.5308 | 8.1071 | 13.4583 | 8.2350 |
| development_2024_2025 | short | Q2 | 3937 | 0.4879 | 0.9291 | 0.0000 | -1.4957 | 1.1020 | 0.5174 | 9.4930 | 22.3175 | 12.6289 |
| development_2024_2025 | short | Q3 | 3911 | 0.4817 | -0.0205 | 0.0000 | -2.8076 | 0.9984 | 0.5075 | 10.7660 | 30.1199 | 17.5224 |
| development_2024_2025 | short | Q4 | 3846 | 0.4860 | -0.0689 | 0.0000 | -4.0660 | 0.9962 | 0.5008 | 11.4849 | 42.7735 | 25.4787 |
| development_2024_2025 | short | Q5 | 3835 | 0.4834 | 0.5434 | -5.0000 | -8.1600 | 1.0145 | 0.4790 | 14.0571 | 89.0868 | 52.5116 |
| holdout_2026 | all | Q1 | 17 | 0.5294 | 9.0588 | 3.0000 | -1.6667 | 2.2222 | 0.5294 | 10.2941 | 24.0588 | 8.9412 |
| holdout_2026 | all | Q2 | 225 | 0.5111 | 3.3467 | 1.0000 | -1.2707 | 1.3420 | 0.5333 | 9.6711 | 26.2000 | 13.1733 |
| holdout_2026 | all | Q3 | 847 | 0.5065 | 1.7462 | 1.0000 | -0.9367 | 1.1431 | 0.5431 | 9.6423 | 31.5596 | 17.1334 |
| holdout_2026 | all | Q4 | 1819 | 0.4959 | 2.0720 | 0.0000 | -3.1400 | 1.1155 | 0.5129 | 11.9351 | 45.4739 | 24.8615 |
| holdout_2026 | all | Q5 | 4226 | 0.5054 | 1.5438 | 1.0000 | -7.0065 | 1.0399 | 0.5071 | 15.0573 | 97.2369 | 55.0795 |
| holdout_2026 | long | Q1 | 10 | 0.6000 | 18.2000 | 7.5000 | 0.3750 | 3.2195 | 0.6000 | 14.6000 | 35.8000 | 10.4000 |
| holdout_2026 | long | Q2 | 105 | 0.4952 | 2.1048 | 0.0000 | -2.9765 | 1.2022 | 0.5143 | 9.4571 | 24.5048 | 13.2000 |
| holdout_2026 | long | Q3 | 438 | 0.5137 | 1.0320 | 1.0000 | -0.9176 | 1.0835 | 0.5434 | 10.4292 | 31.2169 | 16.6918 |
| holdout_2026 | long | Q4 | 953 | 0.5005 | 3.2928 | 1.0000 | -1.7471 | 1.1853 | 0.5173 | 13.6065 | 46.2403 | 24.9391 |
| holdout_2026 | long | Q5 | 2118 | 0.5038 | 2.8338 | 1.0000 | -7.5749 | 1.0736 | 0.5047 | 17.5609 | 97.4518 | 54.2229 |
| holdout_2026 | short | Q1 | 7 | 0.4286 | -4.0000 | -4.0000 | -4.0000 | 0.3636 | 0.4286 | 4.1429 | 7.2857 | 6.8571 |
| holdout_2026 | short | Q2 | 120 | 0.5250 | 4.4333 | 1.0000 | 0.2396 | 1.4797 | 0.5500 | 9.8583 | 27.6833 | 13.1500 |
| holdout_2026 | short | Q3 | 409 | 0.4988 | 2.5110 | 0.0000 | -0.9392 | 1.2087 | 0.5428 | 8.7995 | 31.9267 | 17.6064 |
| holdout_2026 | short | Q4 | 866 | 0.4908 | 0.7286 | 0.0000 | -4.6081 | 1.0402 | 0.5081 | 10.0958 | 44.6305 | 24.7760 |
| holdout_2026 | short | Q5 | 2108 | 0.5071 | 0.2476 | 2.0000 | -6.4295 | 1.0063 | 0.5095 | 12.5417 | 97.0209 | 55.9402 |
| development_2024_2025 | all | ALL | 39741 | 0.4888 | 1.0510 | 0.0000 | -2.2111 | 1.0653 | 0.5138 | 12.0692 | 39.3047 | 22.5434 |
| development_2024_2025 | long | ALL | 20254 | 0.4954 | 1.7824 | 0.0000 | -1.7410 | 1.1146 | 0.5200 | 13.3304 | 39.3464 | 22.0046 |
| development_2024_2025 | short | ALL | 19487 | 0.4820 | 0.2909 | 0.0000 | -2.6972 | 1.0175 | 0.5073 | 10.7584 | 39.2614 | 23.1035 |
| holdout_2026 | all | ALL | 7134 | 0.5034 | 1.7773 | 1.0000 | -4.4716 | 1.0607 | 0.5137 | 13.4371 | 73.8260 | 41.4378 |
| holdout_2026 | long | ALL | 3624 | 0.5041 | 2.7580 | 1.0000 | -4.4676 | 1.0952 | 0.5132 | 15.4161 | 73.6959 | 40.6766 |
| holdout_2026 | short | ALL | 3510 | 0.5026 | 0.7647 | 1.0000 | -4.4751 | 1.0258 | 0.5142 | 11.3937 | 73.9604 | 42.2236 |

### Session-cluster diagnostics

| analysis_period | direction | atr_bin | session_count | positive_session_rate | average_session_mean_pnl_ticks | normal_95pct_ci_low_ticks | normal_95pct_ci_high_ticks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | all | Q1 | 260 | 0.4885 | 1.9239 | 0.8475 | 3.0004 |
| development_2024_2025 | all | Q2 | 381 | 0.4829 | 1.8311 | 0.7184 | 2.9439 |
| development_2024_2025 | all | Q3 | 446 | 0.4753 | 0.4936 | -0.6603 | 1.6476 |
| development_2024_2025 | all | Q4 | 494 | 0.4777 | 1.7425 | -0.6969 | 4.1819 |
| development_2024_2025 | all | Q5 | 498 | 0.4920 | 2.8492 | -0.3853 | 6.0837 |
| development_2024_2025 | long | Q1 | 252 | 0.4524 | 0.6116 | -0.6043 | 1.8276 |
| development_2024_2025 | long | Q2 | 372 | 0.4731 | 0.4679 | -0.9005 | 1.8364 |
| development_2024_2025 | long | Q3 | 440 | 0.4318 | -0.9542 | -2.2869 | 0.3785 |
| development_2024_2025 | long | Q4 | 487 | 0.4641 | 0.7180 | -2.5906 | 4.0266 |
| development_2024_2025 | long | Q5 | 492 | 0.5102 | 3.4135 | -0.7264 | 7.5535 |
| development_2024_2025 | short | Q1 | 254 | 0.4409 | 1.6254 | -0.2655 | 3.5163 |
| development_2024_2025 | short | Q2 | 373 | 0.4718 | 0.7392 | -0.6608 | 2.1392 |
| development_2024_2025 | short | Q3 | 434 | 0.4286 | -0.3980 | -2.1242 | 1.3282 |
| development_2024_2025 | short | Q4 | 485 | 0.4495 | 0.5806 | -2.0755 | 3.2366 |
| development_2024_2025 | short | Q5 | 491 | 0.4114 | -3.1646 | -8.1651 | 1.8359 |
| holdout_2026 | all | Q1 | 3 | 0.3333 | 11.4167 | -21.5463 | 44.3797 |
| holdout_2026 | all | Q2 | 22 | 0.5455 | 5.4639 | -0.1615 | 11.0894 |
| holdout_2026 | all | Q3 | 55 | 0.5091 | 0.7228 | -2.1245 | 3.5700 |
| holdout_2026 | all | Q4 | 99 | 0.5657 | 5.0438 | 0.5430 | 9.5446 |
| holdout_2026 | all | Q5 | 149 | 0.4899 | 2.3495 | -1.9771 | 6.6762 |
| holdout_2026 | long | Q1 | 3 | 0.6667 | 14.1667 | -19.0780 | 47.4113 |
| holdout_2026 | long | Q2 | 16 | 0.3125 | 0.7394 | -8.7045 | 10.1834 |
| holdout_2026 | long | Q3 | 53 | 0.4528 | -0.4150 | -4.4396 | 3.6095 |
| holdout_2026 | long | Q4 | 94 | 0.5851 | 3.7115 | -1.7688 | 9.1918 |
| holdout_2026 | long | Q5 | 149 | 0.4564 | 1.0678 | -5.6093 | 7.7449 |
| holdout_2026 | short | Q1 | 2 | 0.0000 | -4.5833 | -12.5867 | 3.4200 |
| holdout_2026 | short | Q2 | 21 | 0.4762 | 5.5013 | -1.3941 | 12.3968 |
| holdout_2026 | short | Q3 | 53 | 0.5283 | 2.2769 | -2.8425 | 7.3963 |
| holdout_2026 | short | Q4 | 98 | 0.4490 | 1.8680 | -4.3225 | 8.0586 |
| holdout_2026 | short | Q5 | 149 | 0.4631 | -1.0840 | -6.0593 | 3.8913 |

### Continuous ATR correlations

| analysis_period | direction | observation_count | pearson_atr_vs_pnl_ticks | spearman_atr_vs_pnl_ticks | pearson_atr_vs_mfe_ticks | pearson_atr_vs_mae_ticks | pearson_atr_vs_holding_minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | long | 20254 | 0.0275 | -0.0268 | 0.4334 | 0.5275 | 0.1143 |
| development_2024_2025 | short | 19487 | -0.0279 | -0.0581 | 0.4065 | 0.5538 | 0.1175 |
| holdout_2026 | long | 3624 | -0.0235 | -0.0663 | 0.3573 | 0.4979 | 0.1000 |
| holdout_2026 | short | 3510 | -0.0224 | -0.0421 | 0.3820 | 0.4868 | 0.0785 |

### Output files

Outputs are under `results\atr14_body_trailing_w4_2024_2026`.

### Post-run interpretation and validation

- The run produced 46,875 independent trades: 20,254 development longs, 19,487 development shorts, 3,624 holdout longs, and 3,510 holdout shorts. There were no duplicate direction/signal-time records or missing ATR bins. All directional wicks were zero through four ticks, all bodies were at least one tick, all P&L values reconciled exactly to entry and exit prices, and no exit occurred after 15:45 Chicago.
- Exit reasons reconcile to 22,364 original-stop exits, 23,932 trailing-stop exits, and 579 force-closes. Fifty-three signals lacked ATR during the 14-bar warmup after contract changes, and eight lacked a post-entry minute bar. Thirty automated tests pass.
- The locked development boundaries were 25.33, 34.46, 46.14, and 68.59 ATR ticks, equivalent to 6.33, 8.61, 11.53, and 17.15 NQ points. Development observations are balanced by construction. In 2026, 4,226 of 7,134 signals (59.2%) fell in Q5, while only 242 (3.4%) fell in Q1-Q2, demonstrating a large volatility-regime shift.
- ATR strongly scaled excursion but did not predict final direction. Pearson ATR-versus-P&L correlations ranged from -0.028 to +0.027 and Spearman correlations from -0.066 to -0.027. In contrast, ATR-versus-MFE correlations were +0.36 to +0.43 and ATR-versus-MAE correlations were +0.49 to +0.55.
- All-signal development results averaged +1.05 ticks with 1.065 profit factor, while 2026 averaged +1.78 ticks with 1.061 profit factor. However, the 10% trimmed means were -2.21 and -4.47 ticks. The strategy's positive raw average is therefore driven by relatively rare large winners; costs are omitted and would reduce the small gross edge.
- Longs were stronger than shorts overall. Development longs averaged +1.78 ticks with 1.115 profit factor versus +0.29 and 1.017 for shorts. In 2026, longs averaged +2.76 ticks with 1.095 profit factor versus +0.76 and 1.026 for shorts. Every side/period trimmed mean remained negative.
- The best balanced exploratory range was long Q4: ATR greater than 46.14 and no more than 68.59 ticks (11.53-17.15 points). It averaged +2.80 ticks, had a +1 tick median and 1.167 profit factor in development, then +3.29 ticks, a +1 tick median and 1.185 profit factor in 2026. Nevertheless, trimmed means were -2.36 and -1.75 ticks, and session-cluster 95% intervals were [-2.59, +4.03] and [-1.77, +9.19]. The top 1% of winners accounted for about 110% of development net P&L and 79% of 2026 net P&L.
- Long Q5 had larger raw means (+4.67 development, +2.83 holdout) but worse tail dependence: its trimmed means were -3.31 and -7.57 ticks, and its top 1% of trades represented about 136% and 235% of net P&L. Higher ATR therefore increased payoff dispersion more clearly than it improved entry quality.
- Short Q2 was the strongest short candidate: +0.93 development and +4.43 holdout average ticks with profit factors of 1.102 and 1.480. Its development trimmed mean was still -1.50 ticks, only 120 holdout shorts occupied the range, and both session-cluster intervals crossed zero. No short ATR band is reliable enough to select.
- Conclusion: do not add an absolute ATR filter to the Pine strategy yet. ATR is useful as a volatility and risk descriptor, but these bins do not isolate a distributionally robust entry edge. The most informative next test is signal-body size divided by ATR, because the stop activation and trailing distance are body-sized; that ratio directly measures whether the trail is tight or loose relative to current volatility. Any such boundaries should again be learned on development data and locked before holdout evaluation.

## Time-of-day relative volume versus wickless body-trailing outcomes

### Test definition

- Reused every independently simulated five-minute wickless body-trailing trade from the ATR test.
- Relative volume is signal volume divided by the mean volume for the same session-aligned five-minute bucket over the prior 20 completed sessions.
- The signal session is excluded from its own baseline, and each bucket is updated only after the current session is evaluated.
- RVOL quintile boundaries are learned only from 2024-01-01 through 2025-12-31 and applied unchanged through 2026-07-30.
- Trades excluded for unavailable 20-session baseline: 0.

### Locked RVOL ranges

| rvol_bin | lower_rvol_exclusive | upper_rvol_inclusive |
| --- | --- | --- |
| Q1 | -inf | 0.4742 |
| Q2 | 0.4742 | 0.6830 |
| Q3 | 0.6830 | 0.9187 |
| Q4 | 0.9187 | 1.3094 |
| Q5 | 1.3094 | inf |

### Signal-level results

| analysis_period | direction | rvol_bin | observation_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | profit_factor | trail_activation_rate | average_holding_minutes | average_mfe_ticks | average_mae_ticks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | all | Q1 | 7949 | 0.4794 | 0.7768 | 0.0000 | -0.9634 | 1.1042 | 0.5231 | 6.2956 | 17.8480 | 10.3015 |
| development_2024_2025 | all | Q2 | 7948 | 0.4830 | 0.2538 | 0.0000 | -1.9706 | 1.0233 | 0.5132 | 7.9439 | 25.0491 | 14.9850 |
| development_2024_2025 | all | Q3 | 7948 | 0.4996 | 1.0103 | 0.0000 | -1.6865 | 1.0707 | 0.5225 | 10.0437 | 35.3236 | 20.0936 |
| development_2024_2025 | all | Q4 | 7948 | 0.4830 | -0.1548 | 0.0000 | -3.7692 | 0.9922 | 0.4991 | 13.3805 | 46.4657 | 27.6419 |
| development_2024_2025 | all | Q5 | 7948 | 0.4990 | 3.3689 | 0.0000 | -3.8382 | 1.1208 | 0.5111 | 22.6831 | 71.8397 | 39.6965 |
| development_2024_2025 | long | Q1 | 4024 | 0.4861 | 1.2639 | 0.0000 | -0.7345 | 1.1692 | 0.5298 | 6.8052 | 18.5082 | 10.4336 |
| development_2024_2025 | long | Q2 | 4052 | 0.4827 | 0.2369 | 0.0000 | -2.1114 | 1.0212 | 0.5133 | 8.5160 | 25.7539 | 15.4766 |
| development_2024_2025 | long | Q3 | 4055 | 0.5060 | 1.5741 | 1.0000 | -1.2792 | 1.1099 | 0.5305 | 11.1369 | 36.2326 | 20.2550 |
| development_2024_2025 | long | Q4 | 4092 | 0.4932 | 1.2273 | 0.0000 | -2.8317 | 1.0634 | 0.5081 | 14.5921 | 47.8412 | 27.2642 |
| development_2024_2025 | long | Q5 | 4031 | 0.5088 | 4.6264 | 1.0000 | -2.3674 | 1.1823 | 0.5187 | 25.6095 | 68.3205 | 36.5383 |
| development_2024_2025 | short | Q1 | 3925 | 0.4726 | 0.2775 | 0.0000 | -1.1948 | 1.0373 | 0.5162 | 5.7732 | 17.1712 | 10.1661 |
| development_2024_2025 | short | Q2 | 3896 | 0.4833 | 0.2713 | 0.0000 | -1.8262 | 1.0257 | 0.5131 | 7.3488 | 24.3160 | 14.4738 |
| development_2024_2025 | short | Q3 | 3893 | 0.4929 | 0.4231 | 0.0000 | -2.0905 | 1.0297 | 0.5143 | 8.9050 | 34.3768 | 19.9255 |
| development_2024_2025 | short | Q4 | 3856 | 0.4723 | -1.6214 | -3.0000 | -4.7842 | 0.9212 | 0.4896 | 12.0947 | 45.0060 | 28.0428 |
| development_2024_2025 | short | Q5 | 3917 | 0.4889 | 2.0748 | 0.0000 | -5.4293 | 1.0681 | 0.5032 | 19.6714 | 75.4613 | 42.9466 |
| holdout_2026 | all | Q1 | 1044 | 0.4761 | -1.6398 | -3.0000 | -3.4294 | 0.8945 | 0.4952 | 6.3056 | 33.0699 | 20.4828 |
| holdout_2026 | all | Q2 | 1325 | 0.5321 | 4.2989 | 3.0000 | -0.1357 | 1.2394 | 0.5509 | 8.9638 | 50.3947 | 26.4777 |
| holdout_2026 | all | Q3 | 1452 | 0.5041 | -0.8616 | 1.0000 | -5.1282 | 0.9661 | 0.5158 | 10.3492 | 59.7018 | 35.0406 |
| holdout_2026 | all | Q4 | 1639 | 0.4899 | 3.1660 | 0.0000 | -6.9223 | 1.0939 | 0.4960 | 14.4259 | 86.4582 | 47.3948 |
| holdout_2026 | all | Q5 | 1674 | 0.5102 | 2.8417 | 2.0000 | -6.8754 | 1.0619 | 0.5114 | 23.1356 | 117.6732 | 66.0639 |
| holdout_2026 | long | Q1 | 515 | 0.4835 | -0.4777 | -2.0000 | -3.4044 | 0.9696 | 0.4971 | 6.6738 | 34.3029 | 20.6058 |
| holdout_2026 | long | Q2 | 683 | 0.5403 | 5.3192 | 3.0000 | 0.7459 | 1.3047 | 0.5622 | 9.9912 | 50.2284 | 25.7262 |
| holdout_2026 | long | Q3 | 730 | 0.5164 | 0.9027 | 2.0000 | -4.1301 | 1.0359 | 0.5260 | 11.9014 | 61.7589 | 34.7247 |
| holdout_2026 | long | Q4 | 854 | 0.4625 | 0.0246 | -8.0000 | -10.7251 | 1.0007 | 0.4672 | 15.6593 | 81.2354 | 46.7951 |
| holdout_2026 | long | Q5 | 842 | 0.5190 | 7.0404 | 3.5000 | -4.8412 | 1.1608 | 0.5190 | 27.9644 | 119.5285 | 64.0344 |
| holdout_2026 | short | Q1 | 529 | 0.4688 | -2.7713 | -4.0000 | -3.4659 | 0.8197 | 0.4934 | 5.9471 | 31.8696 | 20.3629 |
| holdout_2026 | short | Q2 | 642 | 0.5234 | 3.2134 | 2.5000 | -1.0681 | 1.1738 | 0.5389 | 7.8707 | 50.5717 | 27.2773 |
| holdout_2026 | short | Q3 | 722 | 0.4917 | -2.6454 | 0.0000 | -6.0986 | 0.8970 | 0.5055 | 8.7798 | 57.6219 | 35.3601 |
| holdout_2026 | short | Q4 | 785 | 0.5197 | 6.5834 | 2.0000 | -2.6025 | 1.2029 | 0.5274 | 13.0841 | 92.1401 | 48.0471 |
| holdout_2026 | short | Q5 | 832 | 0.5012 | -1.4075 | 1.0000 | -8.9324 | 0.9707 | 0.5036 | 18.2488 | 115.7957 | 68.1178 |
| development_2024_2025 | all | ALL | 39741 | 0.4888 | 1.0510 | 0.0000 | -2.2111 | 1.0653 | 0.5138 | 12.0692 | 39.3047 | 22.5434 |
| development_2024_2025 | long | ALL | 20254 | 0.4954 | 1.7824 | 0.0000 | -1.7410 | 1.1146 | 0.5200 | 13.3304 | 39.3464 | 22.0046 |
| development_2024_2025 | short | ALL | 19487 | 0.4820 | 0.2909 | 0.0000 | -2.6972 | 1.0175 | 0.5073 | 10.7584 | 39.2614 | 23.1035 |
| holdout_2026 | all | ALL | 7134 | 0.5034 | 1.7773 | 1.0000 | -4.4716 | 1.0607 | 0.5137 | 13.4371 | 73.8260 | 41.4378 |
| holdout_2026 | long | ALL | 3624 | 0.5041 | 2.7580 | 1.0000 | -4.4676 | 1.0952 | 0.5132 | 15.4161 | 73.6959 | 40.6766 |
| holdout_2026 | short | ALL | 3510 | 0.5026 | 0.7647 | 1.0000 | -4.4751 | 1.0258 | 0.5142 | 11.3937 | 73.9604 | 42.2236 |

### Session-cluster diagnostics

| analysis_period | direction | rvol_bin | session_count | positive_session_rate | average_session_mean_pnl_ticks | normal_95pct_ci_low_ticks | normal_95pct_ci_high_ticks |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | all | Q1 | 474 | 0.5211 | 2.2217 | 0.7474 | 3.6960 |
| development_2024_2025 | all | Q2 | 508 | 0.4961 | 0.9992 | -0.4550 | 2.4534 |
| development_2024_2025 | all | Q3 | 511 | 0.5029 | 0.8457 | -1.2411 | 2.9325 |
| development_2024_2025 | all | Q4 | 514 | 0.4591 | -1.2469 | -3.5849 | 1.0912 |
| development_2024_2025 | all | Q5 | 511 | 0.4775 | 1.3888 | -2.3654 | 5.1429 |
| development_2024_2025 | long | Q1 | 451 | 0.5144 | 2.8292 | 1.0115 | 4.6469 |
| development_2024_2025 | long | Q2 | 499 | 0.5030 | 0.5403 | -1.1376 | 2.2181 |
| development_2024_2025 | long | Q3 | 506 | 0.4941 | 1.7212 | -0.8854 | 4.3277 |
| development_2024_2025 | long | Q4 | 510 | 0.4627 | -0.2238 | -3.7956 | 3.3480 |
| development_2024_2025 | long | Q5 | 498 | 0.4880 | 3.2343 | -0.3991 | 6.8677 |
| development_2024_2025 | short | Q1 | 451 | 0.4412 | 0.2974 | -0.8660 | 1.4608 |
| development_2024_2025 | short | Q2 | 491 | 0.4501 | 0.8263 | -1.0803 | 2.7330 |
| development_2024_2025 | short | Q3 | 506 | 0.4545 | 0.6783 | -2.0546 | 3.4111 |
| development_2024_2025 | short | Q4 | 507 | 0.4398 | -3.5324 | -6.4325 | -0.6323 |
| development_2024_2025 | short | Q5 | 498 | 0.4217 | -2.2719 | -7.7095 | 3.1656 |
| holdout_2026 | all | Q1 | 129 | 0.4341 | -1.7836 | -5.4874 | 1.9202 |
| holdout_2026 | all | Q2 | 143 | 0.5734 | 6.7977 | 2.0971 | 11.4984 |
| holdout_2026 | all | Q3 | 148 | 0.4865 | -2.0111 | -6.6597 | 2.6375 |
| holdout_2026 | all | Q4 | 148 | 0.4324 | 3.8867 | -3.1658 | 10.9393 |
| holdout_2026 | all | Q5 | 146 | 0.4932 | 4.1818 | -9.2175 | 17.5811 |
| holdout_2026 | long | Q1 | 113 | 0.4513 | -1.0103 | -5.8912 | 3.8705 |
| holdout_2026 | long | Q2 | 130 | 0.5538 | 7.5399 | 0.7862 | 14.2937 |
| holdout_2026 | long | Q3 | 141 | 0.4965 | -1.9365 | -9.1722 | 5.2993 |
| holdout_2026 | long | Q4 | 146 | 0.4247 | -4.9641 | -13.6470 | 3.7188 |
| holdout_2026 | long | Q5 | 143 | 0.4895 | 5.6290 | -9.9298 | 21.1877 |
| holdout_2026 | short | Q1 | 111 | 0.4595 | -2.6690 | -7.5519 | 2.2139 |
| holdout_2026 | short | Q2 | 136 | 0.5441 | 5.9790 | 0.2951 | 11.6630 |
| holdout_2026 | short | Q3 | 144 | 0.4167 | -4.1368 | -11.0272 | 2.7536 |
| holdout_2026 | short | Q4 | 146 | 0.4795 | 6.5392 | -3.0468 | 16.1251 |
| holdout_2026 | short | Q5 | 137 | 0.4672 | -5.5102 | -18.7588 | 7.7385 |

### Continuous RVOL correlations

| analysis_period | direction | observation_count | pearson_rvol_vs_pnl_ticks | spearman_rvol_vs_pnl_ticks | pearson_rvol_vs_mfe_ticks | pearson_rvol_vs_mae_ticks | pearson_rvol_vs_holding_minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | long | 20254 | 0.0224 | -0.0277 | 0.2618 | 0.3017 | 0.3022 |
| development_2024_2025 | short | 19487 | 0.0244 | -0.0468 | 0.3017 | 0.3558 | 0.2827 |
| holdout_2026 | long | 3624 | 0.0233 | -0.0425 | 0.2740 | 0.3425 | 0.2724 |
| holdout_2026 | short | 3510 | 0.0184 | -0.0344 | 0.2825 | 0.3254 | 0.2801 |

### Output files

Outputs are under `results\rvol20_body_trailing_w4_2024_2026`.

### Post-run RVOL interpretation and validation

- All 46,875 body-trailing trades were matched one-to-one to their resampled source candle. There were no duplicate signals, missing RVOL values, missing bins, or signal-volume mismatches. Every baseline contains exactly 20 prior observations of the same session-aligned five-minute bucket. Thirty-three automated tests pass.
- The locked development boundaries are RVOL 0.4742, 0.6830, 0.9187, and 1.3094. Q1 is at most 47.4% of normal time-of-day volume, Q2 is 47.4%-68.3%, Q3 is 68.3%-91.9%, Q4 is 91.9%-130.9%, and Q5 is above 130.9% of normal volume.
- Relative volume did not monotonically predict final trade P&L. Pearson RVOL-versus-P&L correlations were +0.018 to +0.024, while Spearman correlations were -0.047 to -0.028. Higher RVOL did increase MFE, MAE, and holding time: corresponding Pearson correlations were roughly +0.26 to +0.36 for excursions and +0.27 to +0.30 for duration.
- Signal body size rose sharply with RVOL. Across both directions in development, average body size increased from 13.98 ticks in Q1 to 58.77 ticks in Q5; in 2026 it increased from 28.48 to 97.43 ticks. Because the stop activation and trailing distance equal body size, RVOL changes the strategy's effective risk and holding behavior as well as identifying participation.
- Low-volume Q1 did not hold up. Development longs averaged +1.26 ticks with 1.169 profit factor, but 2026 longs averaged -0.48 with 0.970 profit factor. Shorts averaged +0.28 in development and -2.77 in 2026. Low RVOL is not a stable filter.
- Q2 (RVOL 0.474-0.683) was strong in 2026: longs averaged +5.32 ticks with a +3 median, +0.75 trimmed mean, and 1.305 profit factor; shorts averaged +3.21 with a +2.5 median and 1.174 profit factor. It was not strong in development: long and short averages were only +0.24 and +0.27 ticks, both trimmed means were below -1.8 ticks, and profit factors were near 1.02. The result is specific to 2026 rather than a repeated edge.
- High-volume Q5 longs were the most repeatable raw-average candidate. They averaged +4.63 ticks with a +1 median and 1.182 profit factor in development, then +7.04 ticks with a +3.5 median and 1.161 profit factor in 2026. Yearly means were +5.66 in 2024, +3.08 in 2025, and +7.04 in 2026. Monthly means were positive in 16/24 development months and 4/7 holdout months.
- Q5 long robustness was still weak: trimmed means were -2.37 ticks in development and -4.84 in 2026, session-cluster intervals were [-0.40, +6.87] and [-9.93, +21.19], and the top 1% of winners represented about 126% and 105% of net P&L. High RVOL increases the right tail without improving the typical trade enough to justify a hard filter.
- Short RVOL behavior was unstable. Q4 shorts reversed from -1.62 ticks and 0.921 profit factor in development to +6.58 ticks and 1.203 in 2026. Q5 shorts reversed from +2.07 to -1.41 ticks. No short RVOL range repeated reliably.
- Conclusion: do not add RVOL as a standalone Pine entry filter. It is useful context for expected body size, excursion, and trade duration, but it does not isolate a robust outcome distribution. The next test should jointly examine body-to-ATR ratio and RVOL to separate candle size/risk geometry from participation; boundaries must again be causal and locked before evaluating 2026.

## Body-to-ATR ratio and relative-volume interaction

### Test definition

- Reused the 46,875 independent five-minute wickless body-trailing outcomes.
- Body/ATR is signal body ticks divided by causal five-minute Wilder ATR(14) ticks.
- Body/ATR quintiles are learned only from 2024-2025; the previously locked RVOL20 boundaries are reused unchanged.
- The interaction is a 5x5 body/ATR-by-RVOL grid, evaluated separately for longs and shorts in development and 2026.

### Locked body/ATR ranges

| body_atr_bin | lower_body_atr_exclusive | upper_body_atr_inclusive |
| --- | --- | --- |
| B1 | -inf | 0.2436 |
| B2 | 0.2436 | 0.4234 |
| B3 | 0.4234 | 0.6199 |
| B4 | 0.6199 | 0.9095 |
| B5 | 0.9095 | inf |

### Body/ATR standalone results

| analysis_period | direction | body_atr_bin | observation_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | profit_factor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | all | B1 | 7949 | 0.4526 | 1.1952 | -1.0000 | -0.3852 | 1.2820 |
| development_2024_2025 | all | B2 | 7948 | 0.4918 | 1.0328 | 0.0000 | -1.3269 | 1.1249 |
| development_2024_2025 | all | B3 | 7948 | 0.4903 | 0.1176 | 0.0000 | -2.8604 | 1.0088 |
| development_2024_2025 | all | B4 | 7948 | 0.5048 | 0.7636 | 1.0000 | -3.7923 | 1.0389 |
| development_2024_2025 | all | B5 | 7948 | 0.5045 | 2.1457 | 1.0000 | -6.0726 | 1.0615 |
| development_2024_2025 | long | B1 | 3933 | 0.4569 | 1.1876 | 0.0000 | -0.3340 | 1.2814 |
| development_2024_2025 | long | B2 | 4038 | 0.4946 | 1.5693 | 0.0000 | -1.0934 | 1.1906 |
| development_2024_2025 | long | B3 | 4205 | 0.5004 | 1.0889 | 1.0000 | -2.0710 | 1.0831 |
| development_2024_2025 | long | B4 | 4191 | 0.5101 | 2.3231 | 1.0000 | -3.1202 | 1.1199 |
| development_2024_2025 | long | B5 | 3887 | 0.5138 | 2.7726 | 2.0000 | -4.9486 | 1.0836 |
| development_2024_2025 | short | B1 | 4016 | 0.4485 | 1.2027 | -2.0000 | -0.4337 | 1.2826 |
| development_2024_2025 | short | B2 | 3910 | 0.4890 | 0.4788 | 0.0000 | -1.5652 | 1.0576 |
| development_2024_2025 | short | B3 | 3743 | 0.4790 | -0.9736 | 0.0000 | -3.7359 | 0.9295 |
| development_2024_2025 | short | B4 | 3757 | 0.4988 | -0.9760 | 0.0000 | -4.5188 | 0.9509 |
| development_2024_2025 | short | B5 | 4061 | 0.4957 | 1.5457 | 0.0000 | -7.1942 | 1.0423 |
| holdout_2026 | all | B1 | 1051 | 0.4405 | 2.5300 | -4.0000 | -0.3876 | 1.3667 |
| holdout_2026 | all | B2 | 1347 | 0.5249 | 2.5501 | 2.0000 | -1.5551 | 1.1775 |
| holdout_2026 | all | B3 | 1416 | 0.5169 | 0.0516 | 2.0000 | -4.7945 | 1.0023 |
| holdout_2026 | all | B4 | 1634 | 0.4963 | -1.9982 | 0.0000 | -9.9992 | 0.9424 |
| holdout_2026 | all | B5 | 1686 | 0.5208 | 5.7989 | 5.0000 | -7.7689 | 1.1043 |
| holdout_2026 | long | B1 | 533 | 0.4484 | 2.5929 | -4.0000 | -0.1475 | 1.3859 |
| holdout_2026 | long | B2 | 705 | 0.5333 | 3.4709 | 2.0000 | -0.4637 | 1.2470 |
| holdout_2026 | long | B3 | 723 | 0.5187 | 0.4357 | 3.0000 | -4.2349 | 1.0194 |
| holdout_2026 | long | B4 | 815 | 0.4859 | -3.0331 | -22.0000 | -11.6753 | 0.9144 |
| holdout_2026 | long | B5 | 848 | 0.5200 | 9.8149 | 5.0000 | -6.5132 | 1.1793 |
| holdout_2026 | short | B1 | 518 | 0.4324 | 2.4653 | -4.0000 | -0.6226 | 1.3480 |
| holdout_2026 | short | B2 | 642 | 0.5156 | 1.5389 | 1.0000 | -2.6907 | 1.1046 |
| holdout_2026 | short | B3 | 693 | 0.5152 | -0.3492 | 2.0000 | -5.3604 | 0.9846 |
| holdout_2026 | short | B4 | 819 | 0.5067 | -0.9683 | 1.0000 | -8.2755 | 0.9715 |
| holdout_2026 | short | B5 | 838 | 0.5215 | 1.7351 | 5.0000 | -8.9583 | 1.0307 |

### Repeated-cell diagnostics

| direction | interaction_cell | development_observations | holdout_observations | development_average_ticks | holdout_average_ticks | development_median_ticks | holdout_median_ticks | development_trimmed_ticks | holdout_trimmed_ticks | development_profit_factor | holdout_profit_factor | positive_distribution_both | positive_session_ci_both |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| long | B1_R3 | 686 | 108 | 1.8192 | 6.3519 | 0.0000 | 0.5000 | 0.0273 | 3.1591 | 1.4222 | 2.0394 | 1 | 0 |
| long | B5_R5 | 1603 | 372 | 8.0393 | 17.8091 | 4.0000 | 11.0000 | -3.1216 | -2.6711 | 1.2121 | 1.2837 | 0 | 0 |
| long | B5_R4 | 994 | 233 | 1.4437 | 16.9313 | 3.5000 | 2.0000 | -4.8304 | -1.6952 | 1.0428 | 1.3281 | 0 | 0 |
| short | B5_R4 | 1015 | 238 | -4.8158 | 16.1891 | -17.0000 | 10.5000 | -10.4957 | 2.5052 | 0.8689 | 1.3399 | 0 | 0 |
| long | B4_R2 | 768 | 144 | 0.5638 | 13.5139 | 1.0000 | 8.0000 | -4.0276 | 4.0431 | 1.0346 | 1.5881 | 0 | 0 |
| short | B3_R4 | 773 | 153 | 1.6934 | 9.2680 | 0.0000 | 3.0000 | -2.5073 | 0.7480 | 1.1169 | 1.4009 | 0 | 0 |
| short | B4_R2 | 705 | 137 | -0.3887 | 6.6861 | 1.0000 | 4.0000 | -3.4106 | -0.8378 | 0.9750 | 1.2827 | 0 | 0 |
| long | B3_R2 | 914 | 161 | 1.9573 | 6.5714 | 0.0000 | 6.0000 | -1.6216 | 1.6124 | 1.1718 | 1.4251 | 0 | 0 |
| long | B2_R5 | 497 | 94 | 1.9396 | 5.8511 | 0.0000 | 6.0000 | -1.5965 | 2.4737 | 1.1725 | 1.3991 | 0 | 0 |
| long | B2_R3 | 811 | 149 | 1.8890 | 5.2685 | 1.0000 | 3.0000 | -0.7180 | 0.2479 | 1.2183 | 1.3534 | 0 | 0 |
| short | B1_R2 | 994 | 115 | 0.9296 | 4.8957 | -2.0000 | 0.0000 | -0.5440 | 2.2366 | 1.2176 | 1.8979 | 0 | 0 |
| long | B1_R2 | 988 | 135 | 1.1761 | 4.8741 | -0.5000 | 2.0000 | -0.4129 | 2.2752 | 1.2917 | 1.8940 | 0 | 0 |
| long | B4_R3 | 963 | 185 | 4.1111 | 4.1081 | 1.0000 | 3.0000 | -1.2270 | -4.2685 | 1.2347 | 1.1319 | 0 | 0 |
| short | B1_R3 | 758 | 100 | 2.0356 | 3.8700 | -0.5000 | -5.5000 | 0.0641 | -1.4250 | 1.4537 | 1.4674 | 0 | 0 |
| short | B2_R2 | 973 | 151 | 1.5468 | 3.5430 | 1.0000 | 4.0000 | -0.5597 | -1.2149 | 1.2131 | 1.2671 | 0 | 0 |
| short | B4_R3 | 854 | 187 | 1.9145 | 3.5401 | 2.0000 | 4.0000 | -2.3041 | -2.9934 | 1.1075 | 1.1218 | 0 | 0 |
| long | B2_R4 | 699 | 136 | 3.6266 | 3.0074 | 1.0000 | 3.0000 | -0.6488 | -1.1273 | 1.3884 | 1.1731 | 0 | 0 |
| short | B2_R4 | 608 | 111 | 0.6974 | 2.3874 | 0.0000 | 0.0000 | -2.0061 | -3.8652 | 1.0690 | 1.1288 | 0 | 0 |
| short | B2_R5 | 430 | 89 | -0.9186 | 2.2472 | 0.0000 | 2.0000 | -3.0378 | -4.5342 | 0.9212 | 1.1169 | 0 | 0 |
| long | B2_R1 | 1060 | 159 | 0.8274 | 2.2327 | 0.0000 | 1.0000 | -1.3632 | -2.0155 | 1.1353 | 1.1969 | 0 | 0 |
| long | B2_R2 | 971 | 167 | 0.4418 | 2.0838 | 0.0000 | 1.0000 | -1.4273 | -0.4815 | 1.0563 | 1.1625 | 0 | 0 |
| short | B5_R5 | 1792 | 367 | 6.8689 | 1.9864 | 2.0000 | 12.0000 | -6.5265 | -8.7322 | 1.1533 | 1.0290 | 0 | 0 |
| short | B1_R1 | 1393 | 166 | 0.8428 | 1.6928 | 0.0000 | -4.0000 | -0.3327 | -0.5896 | 1.2477 | 1.3061 | 0 | 0 |
| short | B5_R2 | 372 | 71 | -2.8925 | 1.3239 | -19.5000 | 0.0000 | -8.3725 | -7.3860 | 0.8797 | 1.0318 | 0 | 0 |
| short | B1_R4 | 539 | 79 | 0.3228 | 1.3038 | -3.0000 | -5.0000 | -1.5035 | -1.4000 | 1.0605 | 1.1384 | 0 | 0 |
| long | B1_R1 | 1400 | 145 | 1.2507 | 1.2138 | 0.0000 | -2.0000 | 0.1018 | 0.1624 | 1.3790 | 1.2239 | 0 | 0 |
| long | B1_R5 | 338 | 55 | -0.1095 | 0.8909 | -5.0000 | -9.0000 | -1.9853 | -3.3778 | 0.9833 | 1.0968 | 0 | 0 |
| long | B3_R1 | 831 | 113 | 1.1757 | 0.8496 | 1.0000 | 3.0000 | -1.2346 | -3.0549 | 1.1306 | 1.0492 | 0 | 0 |
| short | B3_R3 | 821 | 156 | -2.7783 | 0.3718 | -8.0000 | 0.5000 | -4.7991 | -7.3175 | 0.8141 | 1.0161 | 0 | 0 |
| short | B2_R3 | 812 | 158 | 0.3473 | 0.1772 | 0.0000 | 1.0000 | -1.9785 | -2.9297 | 1.0387 | 1.0129 | 0 | 0 |
| short | B3_R2 | 852 | 168 | -0.0258 | -0.2679 | 0.0000 | 3.5000 | -3.3270 | -3.1471 | 0.9978 | 0.9852 | 0 | 0 |
| short | B2_R1 | 1087 | 133 | 0.0515 | -0.3008 | 0.0000 | 1.0000 | -1.7026 | -1.5888 | 1.0080 | 0.9733 | 0 | 0 |
| long | B3_R5 | 682 | 119 | 1.1246 | -0.4790 | 1.0000 | 5.0000 | -2.7015 | -3.2577 | 1.0663 | 0.9819 | 0 | 0 |
| long | B3_R3 | 936 | 157 | 0.8900 | -0.9809 | 1.0000 | 0.0000 | -2.1720 | -8.9370 | 1.0663 | 0.9579 | 0 | 0 |
| short | B1_R5 | 332 | 58 | 3.0572 | -0.9828 | -1.0000 | -7.0000 | 0.3308 | -3.8750 | 1.5534 | 0.8969 | 0 | 0 |
| long | B1_R4 | 521 | 90 | 1.0499 | -2.0778 | -4.0000 | -7.0000 | -0.9448 | -5.2500 | 1.1936 | 0.7906 | 0 | 0 |
| short | B4_R4 | 921 | 204 | -3.5516 | -2.3088 | -14.0000 | 1.0000 | -7.9498 | -10.1159 | 0.8502 | 0.9395 | 0 | 0 |
| short | B3_R1 | 716 | 107 | 1.5237 | -3.0187 | 1.0000 | 0.0000 | -1.5087 | -3.4828 | 1.1702 | 0.8098 | 0 | 0 |
| short | B4_R5 | 782 | 209 | -1.3568 | -3.3158 | 1.0000 | 0.0000 | -4.8898 | -12.3846 | 0.9474 | 0.9205 | 0 | 0 |
| long | B3_R4 | 842 | 173 | 0.2530 | -3.6301 | 0.0000 | -18.0000 | -3.4080 | -8.7770 | 1.0163 | 0.8743 | 0 | 0 |
| short | B5_R1 | 234 | 41 | -2.2906 | -4.3171 | 0.0000 | 0.0000 | -6.7287 | -9.0909 | 0.8832 | 0.8754 | 0 | 0 |
| long | B5_R2 | 411 | 76 | -6.9416 | -4.9605 | -20.0000 | -19.5000 | -12.5410 | -10.6129 | 0.7365 | 0.8839 | 0 | 0 |
| long | B4_R5 | 911 | 202 | 4.4654 | -6.1337 | 2.0000 | -29.5000 | -2.6324 | -15.4691 | 1.1833 | 0.8538 | 0 | 0 |
| long | B4_R1 | 513 | 62 | 1.9181 | -6.7903 | 1.0000 | -30.0000 | -2.4526 | -16.1400 | 1.1529 | 0.7699 | 0 | 0 |
| long | B5_R3 | 659 | 131 | -1.8042 | -10.8244 | 1.0000 | 3.0000 | -4.7183 | -17.2857 | 0.9363 | 0.7663 | 0 | 0 |
| short | B3_R5 | 581 | 109 | -6.4389 | -12.3853 | -15.0000 | -19.0000 | -8.8667 | -15.4607 | 0.6864 | 0.6485 | 0 | 0 |
| long | B5_R1 | 220 | 36 | 2.2591 | -12.5556 | 0.5000 | -33.0000 | -5.4091 | -20.7333 | 1.0986 | 0.7386 | 0 | 0 |
| short | B4_R1 | 495 | 82 | -1.4061 | -14.7195 | 1.0000 | -31.5000 | -3.8967 | -19.0000 | 0.8927 | 0.5349 | 0 | 0 |
| long | B4_R4 | 1036 | 222 | 0.2819 | -15.8468 | 0.0000 | -36.0000 | -5.4205 | -24.2809 | 1.0126 | 0.6293 | 0 | 0 |
| short | B5_R3 | 648 | 121 | 0.7222 | -25.1653 | 2.0000 | -39.0000 | -4.4808 | -29.6186 | 1.0270 | 0.5315 | 0 | 0 |

### Continuous interaction regressions

| analysis_period | direction | observation_count | intercept | log_rvol_coefficient | body_atr_ratio_coefficient | interaction_coefficient | r_squared |
| --- | --- | --- | --- | --- | --- | --- | --- |
| development_2024_2025 | long | 20254 | -0.0139 | -0.0509 | 0.0596 | 0.0853 | 0.0022 |
| development_2024_2025 | short | 19487 | -0.0041 | -0.0409 | 0.0068 | 0.0734 | 0.0009 |
| holdout_2026 | long | 3624 | -0.0221 | -0.0957 | 0.0777 | 0.1398 | 0.0056 |
| holdout_2026 | short | 3510 | -0.0583 | -0.0768 | 0.1004 | 0.1188 | 0.0039 |

### Output files

Outputs are under `results\body_atr_rvol_interaction_w4_2024_2026`.

### Post-run interaction interpretation and validation

- All 46,875 trades received a body/ATR bin, the previously locked RVOL bin, and one of 25 interaction cells. There were no duplicates or missing assignments. Development body/ATR quintiles contain 7,948-7,949 combined signals each. Thirty-five automated tests pass.
- The locked body/ATR boundaries are 0.2436, 0.4234, 0.6199, and 0.9095. B1 therefore means the signal body is no more than 24.36% of five-minute ATR; B5 means it is more than 90.95% of ATR. The RVOL boundaries remain 0.4742, 0.6830, 0.9187, and 1.3094.
- Body/ATR alone did not produce a robust cutoff. Long raw averages were positive in every development bin, but all trimmed means were negative. In 2026, long B4 averaged -3.03 ticks with a -22 median, while B5 averaged +9.81 ticks but retained a -6.51 trimmed mean. Short standalone bins were similarly inconsistent.
- The continuous regression confirms that the relationship is weak globally. A model of ATR-normalized P&L using log RVOL, body/ATR, and their interaction explained only 0.09%-0.56% of outcome variance. Any useful relationship is localized and nonlinear rather than a broad monotonic effect.
- Only one of the 50 direction-specific interaction cells passed the predeclared signal-level screen in both periods with at least 300 development and 60 holdout observations: long B1_R3. This means body/ATR `<=0.2436` and RVOL `>0.6830` through `<=0.9187`.
- Long B1_R3 contained 686 development trades: 48.0% profitable, +1.82 average ticks, 0 median, +0.03 trimmed-average ticks, and 1.422 profit factor. It contained 108 holdout trades: 50.0% profitable, +6.35 average ticks, +0.5 median, +3.16 trimmed-average ticks, and 2.039 profit factor.
- Yearly B1_R3 averages were +1.64 ticks in 2024, +2.13 in 2025, and +6.35 in 2026, with profit factors of 1.422, 1.422, and 2.039. Monthly means were positive in 18/24 development months and 4/7 holdout months. June and July 2026 were negative, but contained only six and seven signals.
- B1_R3 was less tail-dependent than earlier candidates. The largest 1% of winners represented about 50% of development net P&L and 17% of holdout net P&L. Average winners/losses were +12.78/-9.07 ticks in development and +24.93/-12.45 in holdout. The average signal body was only 7.39 ticks against 49.99 ATR ticks in development and 11.32 against 82.09 in 2026; average holding time was under two minutes.
- Session clustering is promising but not conclusive. The development session-mean interval was narrowly positive at [+0.02, +3.11] ticks, while the 2026 interval was [-0.53, +9.68]. No interaction cell had a strictly positive session-cluster lower bound in both periods.
- This candidate was selected after inspecting a 25-cell grid for both directions and after viewing 2026. It is therefore a newly mined hypothesis, not validated evidence. No commissions or slippage are included, which matters for a setup with an average holding time under two minutes.
- Recommended locked validation: long five-minute wickless candle with wick `<=4`, body/ATR14 `<=0.2436`, and causal time-of-day RVOL20 `>0.6830` and `<=0.9187`, using the same signal-low stop and one-body activation/trail. Test it unchanged on untouched 2010-2023 data or future observations before adding it to Pine.

## Locked B1_R3 validation on 2010-2023

### Locked rule

- Long five-minute wickless candle with directional wick `<= 4` ticks.
- Signal body divided by causal five-minute Wilder ATR(14) `<= 0.243624`.
- Time-of-day RVOL20 `> 0.683035` and `<= 0.918675`.
- Entry at signal close, initial stop at signal low, trail activation and distance of one signal body.
- One-minute path simulation, conservative original-stop priority, and 15:45 Chicago force-close.
- Thresholds were locked from the 2024-2026 interaction analysis and were not changed using this period.

### Selection funnel

| stage | observation_count |
| --- | --- |
| green_wickless_before_1545 | 282933 |
| with_atr | 282697 |
| with_atr_and_rvol | 280638 |
| body_atr_pass | 60163 |
| rvol_pass | 47876 |
| locked_candidate | 10108 |
| excluded_missing_atr | 236 |
| excluded_missing_rvol_baseline | 2059 |
| excluded_no_future_minute | 1 |

### Aggregate result

| observation_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | profit_factor | average_pnl_atr_units | trail_activation_rate | average_holding_minutes | average_mfe_ticks | average_mae_ticks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10107 | 0.4469 | 0.4872 | 0.0000 | -0.0329 | 1.2656 | 0.0228 | 0.5676 | 2.3440 | 4.0482 | 2.4797 |

### Yearly result

| year | observation_count | profitable_rate | average_pnl_ticks | median_pnl_ticks | trimmed_10pct_average_pnl_ticks | profit_factor |
| --- | --- | --- | --- | --- | --- | --- |
| 2010 | 428 | 0.4042 | 0.1262 | 0.0000 | 0.0058 | 1.1161 |
| 2011 | 796 | 0.4309 | 0.3643 | 0.0000 | -0.0047 | 1.2894 |
| 2012 | 946 | 0.3890 | -0.1300 | 0.0000 | -0.3166 | 0.8959 |
| 2013 | 894 | 0.4150 | 0.2438 | 0.0000 | 0.0126 | 1.2304 |
| 2014 | 744 | 0.4583 | 0.4086 | 0.0000 | 0.0956 | 1.3676 |
| 2015 | 800 | 0.4675 | 0.6425 | 0.0000 | 0.2000 | 1.4251 |
| 2016 | 905 | 0.4541 | 0.5293 | 0.0000 | 0.0441 | 1.3665 |
| 2017 | 1105 | 0.4317 | 0.3086 | 0.0000 | 0.0034 | 1.2482 |
| 2018 | 785 | 0.4739 | 0.8369 | 0.0000 | 0.2687 | 1.4114 |
| 2019 | 928 | 0.4871 | 0.5409 | 0.0000 | 0.0202 | 1.2632 |
| 2020 | 423 | 0.4870 | 1.7683 | 0.0000 | 0.1032 | 1.4558 |
| 2021 | 503 | 0.4592 | 0.0775 | 0.0000 | -0.6303 | 1.0221 |
| 2022 | 305 | 0.4230 | 1.0656 | -3.0000 | -1.0163 | 1.2043 |
| 2023 | 545 | 0.4936 | 1.0569 | 0.0000 | 0.0595 | 1.3328 |

### Session-cluster diagnostic

| session_count | positive_session_rate | average_session_mean_pnl_ticks | median_session_mean_pnl_ticks | session_mean_standard_error_ticks | normal_95pct_ci_low_ticks | normal_95pct_ci_high_ticks |
| --- | --- | --- | --- | --- | --- | --- |
| 3051 | 0.4749 | 0.3993 | 0.0000 | 0.1246 | 0.1551 | 0.6435 |

### Output files

Outputs are under `results\locked_B1_R3_validation_2010_2023`.

### Post-run validation interpretation and audit

- The untouched scan produced 10,107 simulated long trades from July 2010
  through December 2023. There were no duplicate signal/symbol rows, threshold
  violations, P&L reconciliation errors, or exits before entry. Every included
  trade had a complete 20-prior-session RVOL baseline. The selection funnel had
  10,108 qualifying signals; one was excluded because no subsequent one-minute
  bar was available.
- The locked rule retained a positive gross average: +0.4872 tick per trade,
  44.69% profitable, 0 median, and 1.2656 profit factor. The weighted
  session-cluster bootstrap 95% interval for mean P&L was approximately
  [+0.34, +0.64] tick; a year-cluster bootstrap gave approximately
  [+0.30, +0.70]. These intervals measure historical sampling uncertainty and
  do not include candidate-selection uncertainty.
- Breadth was good on the raw mean: 13 of 14 calendar years and 114 of 162
  months were positive. The only negative raw-mean year was 2012 at -0.13 tick.
  Results averaged +0.20 tick in 2010-2014, +0.55 in 2015-2019, and +0.95 in
  2020-2023. This is materially below the +1.82 ticks in the 2024-2025
  discovery period and +6.35 in the previously viewed 2026 period.
- The edge is not robust to trimming. The full-period 10% trimmed mean was
  -0.0329 tick, only 10 of 14 yearly trimmed means were positive, and only 79
  of 162 monthly trimmed means were positive. Removing the largest 1% of trades
  reduced the mean from +0.487 to +0.100 tick; those trades supplied 79.6% of
  total net ticks. Removing the largest 2.5% made the mean negative. The maximum
  winner was +305 ticks versus a -37-tick maximum loss.
- Average winners were +5.19 ticks and average losers -4.21 ticks. The strategy
  therefore depends on the combination of a modest payoff advantage and rare
  right-tail runs, not on winning most trades. Of all exits, 5,714 were trailing
  stops, 4,338 initial stops, and 55 force-closes. Average holding time was 2.34
  minutes.
- Conclusion: the untouched period validates a small positive *gross raw-mean*
  effect and rejects the idea that the large recent averages should be expected
  generally. It does not validate a positive typical-trade or trimmed-mean edge.
  With only +0.487 tick available before commissions, spread, and slippage, the
  rule is not yet economically convincing for live use.
- Recommended next test: keep the signal thresholds and exit logic locked, then
  run a prespecified cost-sensitivity and executable portfolio test (including
  one-position-at-a-time handling for overlapping signals). Do not optimize the
  B1/R3 boundaries on 2010-2023; doing so would consume the validation period and
  recreate the selection-bias problem this test was designed to avoid.
