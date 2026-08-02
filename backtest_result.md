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

