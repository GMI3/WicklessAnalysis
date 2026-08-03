#!/usr/bin/env python3
"""Analyze body-trailing wickless trades across locked ATR(14) ranges."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from wickless_backtest import (
    build_daily_volume_cache,
    build_roll_schedule,
    cache_fingerprint,
    clock_timestamp,
    dataframe_to_markdown,
    iter_active_sessions,
    parse_hhmm,
    resample_session,
    trimmed_mean,
)


@dataclass(frozen=True)
class AtrTrailingConfig:
    input: str
    output_dir: str
    analysis_start: str
    development_end: str
    analysis_end: str
    warmup_calendar_days: int
    wick_ticks: float
    tick_size: float
    atr_length: int
    atr_quantiles: tuple[float, ...]
    timezone: str
    session_start: str
    force_close: str
    session_end: str
    chunk_size: int
    test_name: str
    overwrite: bool
    include_incomplete_sessions: bool


@dataclass
class WilderAtrState:
    length: int
    symbol: str | None = None
    previous_close: float | None = None
    atr: float | None = None
    seed_true_ranges: list[float] | None = None

    def __post_init__(self) -> None:
        if self.length < 1:
            raise ValueError("ATR length must be positive")
        if self.seed_true_ranges is None:
            self.seed_true_ranges = []

    def reset(self, symbol: str) -> None:
        self.symbol = symbol
        self.previous_close = None
        self.atr = None
        self.seed_true_ranges = []

    def update(self, symbol: str, high: float, low: float, close: float) -> float | None:
        if symbol != self.symbol:
            self.reset(symbol)
        true_range = high - low
        if self.previous_close is not None:
            true_range = max(
                true_range,
                abs(high - self.previous_close),
                abs(low - self.previous_close),
            )
        self.previous_close = close
        if self.atr is None:
            assert self.seed_true_ranges is not None
            self.seed_true_ranges.append(float(true_range))
            if len(self.seed_true_ranges) == self.length:
                self.atr = float(np.mean(self.seed_true_ranges))
        else:
            self.atr = ((self.length - 1) * self.atr + float(true_range)) / self.length
        return self.atr


def add_atr(bars: pd.DataFrame, state: WilderAtrState) -> pd.DataFrame:
    result = bars.copy()
    values: list[float] = []
    for row in result.itertuples(index=False):
        value = state.update(str(row.symbol), float(row.high), float(row.low), float(row.close))
        values.append(float(value) if value is not None else math.nan)
    result["atr_points"] = values
    return result


def _minute_arrays(minute_bars: pd.DataFrame, timezone: str) -> dict[str, np.ndarray]:
    frame = minute_bars.sort_values("ts_event").copy()
    frame["local_time"] = frame.ts_event.dt.tz_convert(timezone)
    return {
        "times": pd.DatetimeIndex(frame.local_time).as_unit("ns").asi8,
        "open": frame.open.to_numpy(dtype=float),
        "high": frame.high.to_numpy(dtype=float),
        "low": frame.low.to_numpy(dtype=float),
        "close": frame.close.to_numpy(dtype=float),
    }


def simulate_body_trailing_trade(
    minute_path: dict[str, np.ndarray],
    *,
    direction: str,
    entry_time: pd.Timestamp,
    force_close_time: pd.Timestamp,
    entry_price: float,
    initial_stop: float,
    body_points: float,
    tick_size: float,
) -> dict[str, object] | None:
    """Simulate a signal as an independent trade using one-minute OHLC paths.

    If the original stop and activation are both inside the same unactivated
    minute bar, the original stop wins. Otherwise each minute uses TradingView's
    documented OHLC path heuristic, with ties resolved adverse-first.
    """
    if direction not in {"long", "short"}:
        raise ValueError("direction must be 'long' or 'short'")
    if body_points <= 0 or tick_size <= 0:
        raise ValueError("body_points and tick_size must be positive")

    times = minute_path["times"]
    start_ns = int(entry_time.value)
    force_ns = int(force_close_time.value)
    start = int(np.searchsorted(times, start_ns, side="left"))
    end = int(np.searchsorted(times, force_ns, side="left"))
    if start >= end:
        return None

    sign = 1.0 if direction == "long" else -1.0
    activation_price = entry_price + sign * body_points
    stop_price = float(initial_stop)
    trail_active = False
    activation_time: pd.Timestamp | None = None
    best_price = float(entry_price)
    favorable_price = float(entry_price)
    adverse_price = float(entry_price)
    exit_price: float | None = None
    exit_reason: str | None = None
    exit_index: int | None = None

    def update_seen(price: float) -> None:
        nonlocal favorable_price, adverse_price
        if direction == "long":
            favorable_price = max(favorable_price, price)
            adverse_price = min(adverse_price, price)
        else:
            favorable_price = min(favorable_price, price)
            adverse_price = max(adverse_price, price)

    for index in range(start, end):
        bar_open = float(minute_path["open"][index])
        bar_high = float(minute_path["high"][index])
        bar_low = float(minute_path["low"][index])
        bar_close = float(minute_path["close"][index])
        bar_close_time = pd.Timestamp(int(times[index]), tz="UTC").tz_convert(entry_time.tz) + pd.Timedelta(minutes=1)

        # Price gaps through an already working stop fill at the first available open.
        if (direction == "long" and bar_open <= stop_price) or (
            direction == "short" and bar_open >= stop_price
        ):
            update_seen(bar_open)
            exit_price, exit_reason, exit_index = bar_open, "trailing_stop" if trail_active else "initial_stop", index
            break
        update_seen(bar_open)

        # Preserve the user's conservative ambiguity rule before trail activation.
        reaches_initial_stop = bar_low <= initial_stop if direction == "long" else bar_high >= initial_stop
        reaches_activation = bar_high >= activation_price if direction == "long" else bar_low <= activation_price
        if not trail_active and reaches_initial_stop and reaches_activation:
            update_seen(initial_stop)
            exit_price, exit_reason, exit_index = float(initial_stop), "initial_stop", index
            break

        high_first = abs(bar_open - bar_high) < abs(bar_open - bar_low)
        path = [bar_open, bar_high, bar_low, bar_close] if high_first else [bar_open, bar_low, bar_high, bar_close]
        current = path[0]
        stopped = False
        for target in path[1:]:
            favorable_segment = target > current if direction == "long" else target < current
            if favorable_segment:
                update_seen(target)
                if not trail_active:
                    crosses_activation = target >= activation_price if direction == "long" else target <= activation_price
                    if crosses_activation:
                        trail_active = True
                        activation_time = bar_close_time
                        best_price = target
                        stop_price = best_price - body_points if direction == "long" else best_price + body_points
                else:
                    best_price = max(best_price, target) if direction == "long" else min(best_price, target)
                    candidate = best_price - body_points if direction == "long" else best_price + body_points
                    stop_price = max(stop_price, candidate) if direction == "long" else min(stop_price, candidate)
            else:
                crosses_stop = target <= stop_price if direction == "long" else target >= stop_price
                if crosses_stop:
                    update_seen(stop_price)
                    exit_price = stop_price
                    exit_reason = "trailing_stop" if trail_active else "initial_stop"
                    exit_index = index
                    stopped = True
                    break
                update_seen(target)
            current = target
        if stopped:
            break

    if exit_price is None:
        exit_index = end - 1
        exit_price = float(minute_path["close"][exit_index])
        update_seen(exit_price)
        exit_reason = "force_close"
        exit_time = force_close_time
    else:
        exit_time = pd.Timestamp(int(times[exit_index]), tz="UTC").tz_convert(entry_time.tz) + pd.Timedelta(minutes=1)

    pnl_points = (exit_price - entry_price) * sign
    mfe_points = (favorable_price - entry_price) * sign
    mae_points = (entry_price - adverse_price) * sign
    return {
        "activation_price": activation_price,
        "trail_activated": int(trail_active),
        "activation_time": activation_time.isoformat() if activation_time is not None else "",
        "exit_time": exit_time.isoformat(),
        "exit_price": exit_price,
        "exit_reason": exit_reason,
        "holding_minutes": max(0.0, (exit_time - entry_time).total_seconds() / 60.0),
        "pnl_points": pnl_points,
        "pnl_ticks": pnl_points / tick_size,
        "mfe_points": max(0.0, mfe_points),
        "mfe_ticks": max(0.0, mfe_points / tick_size),
        "mae_points": max(0.0, mae_points),
        "mae_ticks": max(0.0, mae_points / tick_size),
        "best_price": best_price,
        "final_stop_price": stop_price,
    }


def assign_locked_atr_bins(
    trades: pd.DataFrame,
    development_end: str,
    quantiles: tuple[float, ...],
) -> tuple[pd.DataFrame, list[float]]:
    if not quantiles or any(q <= 0 or q >= 1 for q in quantiles) or tuple(sorted(quantiles)) != quantiles:
        raise ValueError("ATR quantiles must be unique, increasing values strictly between zero and one")
    result = trades.copy()
    development = result[result.session_date.astype(str) <= development_end].atr_ticks.astype(float)
    if development.empty:
        raise ValueError("No development trades available for ATR boundaries")
    boundaries = [float(value) for value in development.quantile(list(quantiles), interpolation="linear")]
    if len(set(boundaries)) != len(boundaries):
        raise ValueError("ATR quantile boundaries are not unique")
    edges = [-math.inf, *boundaries, math.inf]
    labels = [f"Q{index + 1}" for index in range(len(edges) - 1)]
    result["atr_bin"] = pd.cut(result.atr_ticks, bins=edges, labels=labels, include_lowest=True, right=True)
    lower_map = {label: edges[index] for index, label in enumerate(labels)}
    upper_map = {label: edges[index + 1] for index, label in enumerate(labels)}
    result["atr_bin_lower_ticks"] = result.atr_bin.astype(str).map(lower_map)
    result["atr_bin_upper_ticks"] = result.atr_bin.astype(str).map(upper_map)
    return result, boundaries


def summarize_trades(trades: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for keys, group in trades.groupby(groups, observed=True, sort=True):
        key_values = keys if isinstance(keys, tuple) else (keys,)
        pnl = group.pnl_ticks.astype(float)
        wins, losses = pnl[pnl > 0], pnl[pnl < 0]
        row = dict(zip(groups, key_values))
        row.update({
            "observation_count": len(group),
            "profitable_count": int((pnl > 0).sum()),
            "losing_count": int((pnl < 0).sum()),
            "breakeven_count": int((pnl == 0).sum()),
            "profitable_rate": float((pnl > 0).mean()),
            "average_pnl_ticks": float(pnl.mean()),
            "median_pnl_ticks": float(pnl.median()),
            "trimmed_10pct_average_pnl_ticks": trimmed_mean(pnl),
            "pnl_stddev_ticks": float(pnl.std(ddof=0)),
            "pnl_10th_percentile_ticks": float(pnl.quantile(0.10)),
            "pnl_90th_percentile_ticks": float(pnl.quantile(0.90)),
            "profit_factor": float(wins.sum() / -losses.sum()) if len(losses) else math.nan,
            "average_pnl_atr_units": float(group.pnl_atr_units.mean()),
            "median_pnl_atr_units": float(group.pnl_atr_units.median()),
            "trimmed_10pct_average_pnl_atr_units": trimmed_mean(group.pnl_atr_units),
            "average_atr_ticks": float(group.atr_ticks.mean()),
            "median_atr_ticks": float(group.atr_ticks.median()),
            "average_body_ticks": float(group.body_ticks.mean()),
            "average_initial_risk_ticks": float(group.initial_risk_ticks.mean()),
            "trail_activation_rate": float(group.trail_activated.mean()),
            "initial_stop_rate": float((group.exit_reason == "initial_stop").mean()),
            "trailing_stop_rate": float((group.exit_reason == "trailing_stop").mean()),
            "force_close_rate": float((group.exit_reason == "force_close").mean()),
            "average_holding_minutes": float(group.holding_minutes.mean()),
            "median_holding_minutes": float(group.holding_minutes.median()),
            "average_mfe_ticks": float(group.mfe_ticks.mean()),
            "median_mfe_ticks": float(group.mfe_ticks.median()),
            "average_mae_ticks": float(group.mae_ticks.mean()),
            "median_mae_ticks": float(group.mae_ticks.median()),
            "average_mfe_atr_units": float(group.mfe_atr_units.mean()),
            "average_mae_atr_units": float(group.mae_atr_units.mean()),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def session_cluster_summary(session_summary: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for keys, group in session_summary.groupby(["analysis_period", "direction", "atr_bin"], observed=True, sort=True):
        values = group.average_pnl_ticks.astype(float)
        count = len(values)
        standard_error = float(values.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(values.mean())
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], "atr_bin": keys[2],
            "session_count": count,
            "positive_session_rate": float((values > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(values.median()),
            "session_mean_standard_error_ticks": standard_error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * standard_error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * standard_error if count > 1 else math.nan,
        })
    return pd.DataFrame(rows)


def correlation_summary(trades: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for keys, group in trades.groupby(["analysis_period", "direction"], sort=True):
        atr_rank = group.atr_ticks.rank(method="average")
        pnl_rank = group.pnl_ticks.rank(method="average")
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], "observation_count": len(group),
            "pearson_atr_vs_pnl_ticks": float(group.atr_ticks.corr(group.pnl_ticks, method="pearson")),
            "spearman_atr_vs_pnl_ticks": float(atr_rank.corr(pnl_rank, method="pearson")),
            "pearson_atr_vs_mfe_ticks": float(group.atr_ticks.corr(group.mfe_ticks, method="pearson")),
            "pearson_atr_vs_mae_ticks": float(group.atr_ticks.corr(group.mae_ticks, method="pearson")),
            "pearson_atr_vs_holding_minutes": float(group.atr_ticks.corr(group.holding_minutes, method="pearson")),
        })
    return pd.DataFrame(rows)


def _with_combined_direction(trades: pd.DataFrame) -> pd.DataFrame:
    combined = trades.copy()
    combined["direction"] = "all"
    return pd.concat([trades, combined], ignore_index=True)


def append_report(
    config: AtrTrailingConfig,
    boundaries: list[float],
    summary: pd.DataFrame,
    cluster: pd.DataFrame,
    correlations: pd.DataFrame,
    output_dir: Path,
    excluded_no_atr: int,
    excluded_no_future: int,
) -> None:
    boundary_rows = []
    edges = [-math.inf, *boundaries, math.inf]
    for index in range(len(edges) - 1):
        boundary_rows.append({
            "atr_bin": f"Q{index + 1}",
            "lower_atr_ticks_exclusive": edges[index],
            "upper_atr_ticks_inclusive": edges[index + 1],
            "lower_atr_points_exclusive": edges[index] * config.tick_size,
            "upper_atr_points_inclusive": edges[index + 1] * config.tick_size,
        })
    boundary_frame = pd.DataFrame(boundary_rows)
    display_columns = [
        "analysis_period", "direction", "atr_bin", "observation_count", "profitable_rate",
        "average_pnl_ticks", "median_pnl_ticks", "trimmed_10pct_average_pnl_ticks",
        "profit_factor", "average_pnl_atr_units", "trail_activation_rate", "average_holding_minutes",
        "average_mfe_ticks", "average_mae_ticks",
    ]
    cluster_columns = [
        "analysis_period", "direction", "atr_bin", "session_count", "positive_session_rate",
        "average_session_mean_pnl_ticks", "normal_95pct_ci_low_ticks", "normal_95pct_ci_high_ticks",
    ]
    lines = [
        "", "## Five-minute ATR(14) ranges versus wickless body-trailing outcomes", "",
        "### Test definition", "",
        f"- All green and red five-minute wickless candles with directional wick `<= {config.wick_ticks:g}` ticks.",
        "- Each signal is an independent trade entered at its five-minute close; overlapping trades are retained.",
        "- Initial stop is the signal low for longs and signal high for shorts.",
        "- The trail activates after one signal body of favorable movement and trails the best price by one body.",
        "- One-minute source bars determine stops and trailing updates. If original stop and activation occur in the same unactivated minute, the original stop wins.",
        f"- Survivors are force-closed at {config.force_close} Chicago; no commission or slippage is included.",
        f"- Causal five-minute Wilder ATR({config.atr_length}) resets at contract rolls to prevent artificial roll gaps from entering ATR.",
        f"- Quintile boundaries are learned only from {config.analysis_start} through {config.development_end} and applied unchanged afterward.",
        f"- Excluded for unavailable ATR after contract resets: {excluded_no_atr:,}; excluded for no post-entry minute data: {excluded_no_future:,}.",
        "", "### Locked ATR ranges", "", dataframe_to_markdown(boundary_frame),
        "", "### Signal-level results", "", dataframe_to_markdown(summary[display_columns]),
        "", "### Session-cluster diagnostics", "", dataframe_to_markdown(cluster[cluster_columns]),
        "", "### Continuous ATR correlations", "", dataframe_to_markdown(correlations),
        "", "### Output files", "", f"Outputs are under `{output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def run(config: AtrTrailingConfig) -> None:
    input_path = Path(config.input)
    output_dir = Path(config.output_dir)
    protected = {"atr_trailing_trades.csv", "atr_range_summary.csv", "run_config.json"}
    if any((output_dir / name).exists() for name in protected) and not config.overwrite:
        raise SystemExit("ATR trailing outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)

    cache_dir = output_dir.parent / ".cache"
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily = build_daily_volume_cache(
        input_path,
        cache_dir / f"daily_volume_{fingerprint}.csv",
        cache_dir / f"daily_volume_{fingerprint}.json",
        config.timezone,
        parse_hhmm(config.session_start),
        config.chunk_size,
    )
    schedule = build_roll_schedule(daily)
    schedule.to_csv(output_dir / "roll_schedule.csv", index=False)
    source_last_session = str(daily.session_date.max())
    scan_start = (date.fromisoformat(config.analysis_start) - timedelta(days=config.warmup_calendar_days)).isoformat()
    atr_state = WilderAtrState(config.atr_length)
    threshold_points = config.wick_ticks * config.tick_size + 1e-12
    trade_rows: list[dict[str, object]] = []
    quality_rows: list[dict[str, object]] = []
    excluded_no_atr = excluded_no_future = processed = excluded_sessions = 0

    for session_day, minute_bars in iter_active_sessions(
        input_path, schedule, scan_start, config.analysis_end, config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    ):
        latest = minute_bars.ts_event.max().tz_convert(config.timezone)
        session_end_time = clock_timestamp(session_day, parse_hhmm(config.session_end), config.timezone)
        complete = session_day < source_last_session or latest + pd.Timedelta(minutes=1) >= session_end_time
        include = complete or config.include_incomplete_sessions
        quality_rows.append({
            "session_date": session_day, "warmup_session": int(session_day < config.analysis_start),
            "latest_active_contract_bar": latest.isoformat(), "complete": int(complete), "included": int(include),
        })
        if not include:
            excluded_sessions += 1
            continue
        processed += 1
        bars = resample_session(
            minute_bars, 5, config.timezone,
            parse_hhmm(config.session_start), parse_hhmm(config.session_end),
        )
        if bars.empty:
            continue
        bars = add_atr(bars, atr_state)
        if session_day < config.analysis_start:
            continue

        green = (bars.close > bars.open) & ((bars.open - bars.low) <= threshold_points)
        red = (bars.close < bars.open) & ((bars.high - bars.open) <= threshold_points)
        force_close_time = clock_timestamp(session_day, parse_hhmm(config.force_close), config.timezone)
        minute_path = _minute_arrays(minute_bars, config.timezone)
        for signal_index in np.flatnonzero((green | red).to_numpy()):
            signal = bars.iloc[signal_index]
            entry_time = signal.bar_close
            if entry_time >= force_close_time:
                continue
            if not math.isfinite(float(signal.atr_points)):
                excluded_no_atr += 1
                continue
            direction = "long" if bool(green.iloc[signal_index]) else "short"
            entry_price = float(signal.close)
            initial_stop = float(signal.low) if direction == "long" else float(signal.high)
            body_points = abs(float(signal.close) - float(signal.open))
            simulated = simulate_body_trailing_trade(
                minute_path,
                direction=direction,
                entry_time=entry_time,
                force_close_time=force_close_time,
                entry_price=entry_price,
                initial_stop=initial_stop,
                body_points=body_points,
                tick_size=config.tick_size,
            )
            if simulated is None:
                excluded_no_future += 1
                continue
            row = {
                "test_name": config.test_name,
                "session_date": session_day,
                "month": session_day[:7],
                "analysis_period": "development_2024_2025" if session_day <= config.development_end else "holdout_2026",
                "direction": direction,
                "signal_time": signal.bar_start.isoformat(),
                "entry_time": entry_time.isoformat(),
                "symbol": signal.symbol,
                "signal_open": float(signal.open), "signal_high": float(signal.high),
                "signal_low": float(signal.low), "signal_close": entry_price,
                "signal_volume": int(signal.volume),
                "source_minutes": int(signal.source_minutes),
                "wick_ticks": (float(signal.open) - float(signal.low)) / config.tick_size if direction == "long" else (float(signal.high) - float(signal.open)) / config.tick_size,
                "body_points": body_points,
                "body_ticks": body_points / config.tick_size,
                "initial_stop": initial_stop,
                "initial_risk_ticks": abs(entry_price - initial_stop) / config.tick_size,
                "atr_length": config.atr_length,
                "atr_points": float(signal.atr_points),
                "atr_ticks": float(signal.atr_points) / config.tick_size,
            }
            row.update(simulated)
            trade_rows.append(row)
        if processed % 100 == 0:
            print(f"Processed {processed} sessions; trades={len(trade_rows)}", flush=True)

    if not trade_rows:
        raise RuntimeError("No eligible trades were produced")
    trades = pd.DataFrame(trade_rows)
    trades, boundaries = assign_locked_atr_bins(trades, config.development_end, config.atr_quantiles)
    trades["pnl_atr_units"] = trades.pnl_ticks / trades.atr_ticks
    trades["mfe_atr_units"] = trades.mfe_ticks / trades.atr_ticks
    trades["mae_atr_units"] = trades.mae_ticks / trades.atr_ticks
    analysis = _with_combined_direction(trades)
    summary = summarize_trades(analysis, ["analysis_period", "direction", "atr_bin"])
    overall = summarize_trades(analysis.assign(atr_bin="ALL"), ["analysis_period", "direction", "atr_bin"])
    summary = pd.concat([summary, overall], ignore_index=True)
    monthly = summarize_trades(analysis, ["month", "analysis_period", "direction", "atr_bin"])
    sessions = summarize_trades(analysis, ["session_date", "analysis_period", "direction", "atr_bin"])
    cluster = session_cluster_summary(sessions)
    correlations = correlation_summary(trades)

    trades.to_csv(output_dir / "atr_trailing_trades.csv", index=False)
    summary.to_csv(output_dir / "atr_range_summary.csv", index=False)
    monthly.to_csv(output_dir / "atr_monthly_summary.csv", index=False)
    sessions.to_csv(output_dir / "atr_session_summary.csv", index=False)
    cluster.to_csv(output_dir / "atr_session_cluster_summary.csv", index=False)
    correlations.to_csv(output_dir / "atr_correlation_summary.csv", index=False)
    pd.DataFrame(quality_rows).to_csv(output_dir / "session_quality.csv", index=False)
    boundary_payload = {
        "source_period": [config.analysis_start, config.development_end],
        "quantiles": list(config.atr_quantiles),
        "boundary_ticks": boundaries,
        "boundary_points": [value * config.tick_size for value in boundaries],
    }
    (output_dir / "atr_boundaries.json").write_text(json.dumps(boundary_payload, indent=2), encoding="utf-8")
    run_payload = asdict(config) | {
        "locked_atr_boundary_ticks": boundaries,
        "excluded_no_atr": excluded_no_atr,
        "excluded_no_future_data": excluded_no_future,
        "processed_sessions_including_warmup": processed,
        "excluded_incomplete_sessions": excluded_sessions,
    }
    (output_dir / "run_config.json").write_text(json.dumps(run_payload, indent=2), encoding="utf-8")
    append_report(config, boundaries, summary, cluster, correlations, output_dir, excluded_no_atr, excluded_no_future)
    print(f"Completed {len(trades)} trades. Results: {output_dir}", flush=True)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--analysis-start", default="2024-01-01")
    result.add_argument("--development-end", default="2025-12-31")
    result.add_argument("--analysis-end", default="2026-07-30")
    result.add_argument("--warmup-calendar-days", type=int, default=30)
    result.add_argument("--wick-ticks", type=float, default=4.0)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--atr-length", type=int, default=14)
    result.add_argument("--atr-quantiles", type=float, nargs="+", default=(0.2, 0.4, 0.6, 0.8))
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--force-close", default="15:45")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", default="All five-minute wickless <=4: ATR14 quintiles and body trailing")
    result.add_argument("--overwrite", action="store_true")
    result.add_argument("--include-incomplete-sessions", action="store_true")
    return result


def parse_config(args: argparse.Namespace) -> AtrTrailingConfig:
    if not (args.analysis_start <= args.development_end < args.analysis_end):
        raise SystemExit("Expected analysis-start <= development-end < analysis-end")
    if args.warmup_calendar_days < 1:
        raise SystemExit("--warmup-calendar-days must be positive")
    return AtrTrailingConfig(
        input=args.input, output_dir=args.output_dir,
        analysis_start=args.analysis_start, development_end=args.development_end,
        analysis_end=args.analysis_end, warmup_calendar_days=args.warmup_calendar_days,
        wick_ticks=args.wick_ticks, tick_size=args.tick_size, atr_length=args.atr_length,
        atr_quantiles=tuple(args.atr_quantiles), timezone=args.timezone,
        session_start=args.session_start, force_close=args.force_close,
        session_end=args.session_end, chunk_size=args.chunk_size,
        test_name=args.test_name, overwrite=args.overwrite,
        include_incomplete_sessions=args.include_incomplete_sessions,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(parse_config(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
