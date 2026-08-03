#!/usr/bin/env python3
"""Analyze wickless body-trailing outcomes by causal time-of-day relative volume."""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Sequence

import pandas as pd

from atr_trailing_analysis import summarize_trades
from wickless_backtest import (
    build_daily_volume_cache,
    build_roll_schedule,
    cache_fingerprint,
    clock_timestamp,
    dataframe_to_markdown,
    iter_active_sessions,
    parse_hhmm,
    resample_session,
)


@dataclass(frozen=True)
class RelativeVolumeConfig:
    input: str
    input_trades: str
    output_dir: str
    analysis_start: str
    development_end: str
    analysis_end: str
    warmup_calendar_days: int
    volume_lookback_sessions: int
    rvol_quantiles: tuple[float, ...]
    timezone: str
    session_start: str
    session_end: str
    chunk_size: int
    test_name: str
    overwrite: bool
    include_incomplete_sessions: bool


def causal_session_bucket_rvol(
    sessions: Sequence[tuple[str, pd.DataFrame]],
    lookback_sessions: int,
) -> pd.DataFrame:
    """Return per-bar RVOL using only prior occurrences of the same session bucket."""
    if lookback_sessions < 1:
        raise ValueError("lookback_sessions must be positive")
    histories: dict[int, deque[float]] = defaultdict(lambda: deque(maxlen=lookback_sessions))
    rows: list[dict[str, object]] = []
    for session_day, bars in sessions:
        current_rows: list[tuple[int, float]] = []
        for bar in bars.itertuples(index=False):
            bucket = int(bar.bucket)
            volume = float(bar.volume)
            history = histories[bucket]
            baseline = sum(history) / len(history) if len(history) == lookback_sessions else math.nan
            rows.append({
                "session_date": session_day,
                "signal_time": bar.bar_start.isoformat(),
                "bucket": bucket,
                "signal_volume": volume,
                "volume_baseline": baseline,
                "baseline_sample_count": len(history),
                "relative_volume": volume / baseline if math.isfinite(baseline) and baseline > 0 else math.nan,
            })
            current_rows.append((bucket, volume))
        # Update only after every current-session baseline has been evaluated.
        for bucket, volume in current_rows:
            histories[bucket].append(volume)
    return pd.DataFrame(rows)


def assign_locked_rvol_bins(
    trades: pd.DataFrame,
    development_end: str,
    quantiles: tuple[float, ...],
) -> tuple[pd.DataFrame, list[float]]:
    if not quantiles or any(q <= 0 or q >= 1 for q in quantiles) or tuple(sorted(set(quantiles))) != quantiles:
        raise ValueError("RVOL quantiles must be unique, increasing values strictly between zero and one")
    result = trades.copy()
    development = result[result.session_date.astype(str) <= development_end].relative_volume.astype(float)
    if development.empty:
        raise ValueError("No development trades available for RVOL boundaries")
    boundaries = [float(value) for value in development.quantile(list(quantiles), interpolation="linear")]
    if len(set(boundaries)) != len(boundaries):
        raise ValueError("RVOL quantile boundaries are not unique")
    edges = [-math.inf, *boundaries, math.inf]
    labels = [f"Q{index + 1}" for index in range(len(edges) - 1)]
    result["rvol_bin"] = pd.cut(result.relative_volume, edges, labels=labels, include_lowest=True, right=True)
    lower = {label: edges[index] for index, label in enumerate(labels)}
    upper = {label: edges[index + 1] for index, label in enumerate(labels)}
    result["rvol_bin_lower_exclusive"] = result.rvol_bin.astype(str).map(lower)
    result["rvol_bin_upper_inclusive"] = result.rvol_bin.astype(str).map(upper)
    return result, boundaries


def _with_combined_direction(trades: pd.DataFrame) -> pd.DataFrame:
    combined = trades.copy()
    combined["direction"] = "all"
    return pd.concat([trades, combined], ignore_index=True)


def session_cluster_summary(session_summary: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    groups = ["analysis_period", "direction", "rvol_bin"]
    for keys, group in session_summary.groupby(groups, observed=True, sort=True):
        values = group.average_pnl_ticks.astype(float)
        count = len(values)
        error = float(values.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(values.mean())
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], "rvol_bin": keys[2],
            "session_count": count,
            "positive_session_rate": float((values > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(values.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    return pd.DataFrame(rows)


def correlation_summary(trades: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for keys, group in trades.groupby(["analysis_period", "direction"], sort=True):
        rvol_rank = group.relative_volume.rank(method="average")
        pnl_rank = group.pnl_ticks.rank(method="average")
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], "observation_count": len(group),
            "pearson_rvol_vs_pnl_ticks": float(group.relative_volume.corr(group.pnl_ticks)),
            "spearman_rvol_vs_pnl_ticks": float(rvol_rank.corr(pnl_rank)),
            "pearson_rvol_vs_mfe_ticks": float(group.relative_volume.corr(group.mfe_ticks)),
            "pearson_rvol_vs_mae_ticks": float(group.relative_volume.corr(group.mae_ticks)),
            "pearson_rvol_vs_holding_minutes": float(group.relative_volume.corr(group.holding_minutes)),
        })
    return pd.DataFrame(rows)


def append_report(
    config: RelativeVolumeConfig,
    boundaries: list[float],
    summary: pd.DataFrame,
    cluster: pd.DataFrame,
    correlations: pd.DataFrame,
    output_dir: Path,
    excluded_missing_baseline: int,
) -> None:
    edges = [-math.inf, *boundaries, math.inf]
    boundary_frame = pd.DataFrame([
        {
            "rvol_bin": f"Q{index + 1}",
            "lower_rvol_exclusive": edges[index],
            "upper_rvol_inclusive": edges[index + 1],
        }
        for index in range(len(edges) - 1)
    ])
    result_columns = [
        "analysis_period", "direction", "rvol_bin", "observation_count", "profitable_rate",
        "average_pnl_ticks", "median_pnl_ticks", "trimmed_10pct_average_pnl_ticks",
        "profit_factor", "trail_activation_rate", "average_holding_minutes",
        "average_mfe_ticks", "average_mae_ticks",
    ]
    cluster_columns = [
        "analysis_period", "direction", "rvol_bin", "session_count", "positive_session_rate",
        "average_session_mean_pnl_ticks", "normal_95pct_ci_low_ticks", "normal_95pct_ci_high_ticks",
    ]
    lines = [
        "", "## Time-of-day relative volume versus wickless body-trailing outcomes", "",
        "### Test definition", "",
        "- Reused every independently simulated five-minute wickless body-trailing trade from the ATR test.",
        f"- Relative volume is signal volume divided by the mean volume for the same session-aligned five-minute bucket over the prior {config.volume_lookback_sessions} completed sessions.",
        "- The signal session is excluded from its own baseline, and each bucket is updated only after the current session is evaluated.",
        f"- RVOL quintile boundaries are learned only from {config.analysis_start} through {config.development_end} and applied unchanged through {config.analysis_end}.",
        f"- Trades excluded for unavailable 20-session baseline: {excluded_missing_baseline:,}.",
        "", "### Locked RVOL ranges", "", dataframe_to_markdown(boundary_frame),
        "", "### Signal-level results", "", dataframe_to_markdown(summary[result_columns]),
        "", "### Session-cluster diagnostics", "", dataframe_to_markdown(cluster[cluster_columns]),
        "", "### Continuous RVOL correlations", "", dataframe_to_markdown(correlations),
        "", "### Output files", "", f"Outputs are under `{output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def run(config: RelativeVolumeConfig) -> None:
    input_path = Path(config.input)
    trade_path = Path(config.input_trades)
    output_dir = Path(config.output_dir)
    protected = {"rvol_trailing_trades.csv", "rvol_range_summary.csv", "run_config.json"}
    if any((output_dir / name).exists() for name in protected) and not config.overwrite:
        raise SystemExit("Relative-volume outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)

    trades = pd.read_csv(trade_path)
    required = {"session_date", "signal_time", "signal_volume", "direction", "pnl_ticks"}
    missing = required - set(trades.columns)
    if missing:
        raise ValueError(f"Input trades missing columns: {sorted(missing)}")
    trades["session_date"] = trades.session_date.astype(str)
    trades = trades[(trades.session_date >= config.analysis_start) & (trades.session_date <= config.analysis_end)].copy()
    wanted_times = set(trades.signal_time.astype(str))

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
    histories: dict[int, deque[float]] = defaultdict(lambda: deque(maxlen=config.volume_lookback_sessions))
    context_rows: list[dict[str, object]] = []
    quality_rows: list[dict[str, object]] = []
    processed = excluded_sessions = 0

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
        pending: list[tuple[int, float]] = []
        for bar in bars.itertuples(index=False):
            bucket = int(bar.bucket)
            volume = float(bar.volume)
            signal_time = bar.bar_start.isoformat()
            history = histories[bucket]
            if signal_time in wanted_times:
                baseline = sum(history) / len(history) if len(history) == config.volume_lookback_sessions else math.nan
                context_rows.append({
                    "session_date": session_day, "signal_time": signal_time,
                    "session_bucket": bucket, "resampled_signal_volume": volume,
                    "volume_baseline_20_sessions": baseline,
                    "baseline_sample_count": len(history),
                    "relative_volume": volume / baseline if math.isfinite(baseline) and baseline > 0 else math.nan,
                })
            pending.append((bucket, volume))
        for bucket, volume in pending:
            histories[bucket].append(volume)
        if processed % 100 == 0:
            print(f"Processed {processed} sessions; matched contexts={len(context_rows)}", flush=True)

    context = pd.DataFrame(context_rows)
    if context.signal_time.duplicated().any():
        raise RuntimeError("Duplicate signal-time RVOL contexts")
    enriched = trades.merge(context, on=["session_date", "signal_time"], how="left", validate="one_to_one")
    volume_mismatch = (enriched.signal_volume.astype(float) - enriched.resampled_signal_volume.astype(float)).abs() > 1e-9
    if volume_mismatch.fillna(False).any():
        raise RuntimeError("Signal volumes do not reconcile to resampled source bars")
    excluded_missing_baseline = int(enriched.relative_volume.isna().sum())
    enriched = enriched[enriched.relative_volume.notna()].copy()
    enriched, boundaries = assign_locked_rvol_bins(enriched, config.development_end, config.rvol_quantiles)

    analysis = _with_combined_direction(enriched)
    summary = summarize_trades(analysis, ["analysis_period", "direction", "rvol_bin"])
    overall = summarize_trades(analysis.assign(rvol_bin="ALL"), ["analysis_period", "direction", "rvol_bin"])
    summary = pd.concat([summary, overall], ignore_index=True)
    monthly = summarize_trades(analysis, ["month", "analysis_period", "direction", "rvol_bin"])
    yearly_source = analysis.copy()
    yearly_source["year"] = yearly_source.session_date.astype(str).str[:4]
    yearly = summarize_trades(yearly_source, ["year", "direction", "rvol_bin"])
    sessions = summarize_trades(analysis, ["session_date", "analysis_period", "direction", "rvol_bin"])
    cluster = session_cluster_summary(sessions)
    correlations = correlation_summary(enriched)

    enriched.to_csv(output_dir / "rvol_trailing_trades.csv", index=False)
    summary.to_csv(output_dir / "rvol_range_summary.csv", index=False)
    monthly.to_csv(output_dir / "rvol_monthly_summary.csv", index=False)
    yearly.to_csv(output_dir / "rvol_yearly_summary.csv", index=False)
    sessions.to_csv(output_dir / "rvol_session_summary.csv", index=False)
    cluster.to_csv(output_dir / "rvol_session_cluster_summary.csv", index=False)
    correlations.to_csv(output_dir / "rvol_correlation_summary.csv", index=False)
    pd.DataFrame(quality_rows).to_csv(output_dir / "session_quality.csv", index=False)
    boundary_payload = {
        "source_period": [config.analysis_start, config.development_end],
        "quantiles": list(config.rvol_quantiles), "rvol_boundaries": boundaries,
    }
    (output_dir / "rvol_boundaries.json").write_text(json.dumps(boundary_payload, indent=2), encoding="utf-8")
    run_payload = asdict(config) | {
        "locked_rvol_boundaries": boundaries,
        "excluded_missing_baseline": excluded_missing_baseline,
        "processed_sessions_including_warmup": processed,
        "excluded_incomplete_sessions": excluded_sessions,
    }
    (output_dir / "run_config.json").write_text(json.dumps(run_payload, indent=2), encoding="utf-8")
    append_report(config, boundaries, summary, cluster, correlations, output_dir, excluded_missing_baseline)
    print(f"Completed {len(enriched)} RVOL-enriched trades. Results: {output_dir}", flush=True)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--input-trades", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--analysis-start", default="2024-01-01")
    result.add_argument("--development-end", default="2025-12-31")
    result.add_argument("--analysis-end", default="2026-07-30")
    result.add_argument("--warmup-calendar-days", type=int, default=60)
    result.add_argument("--volume-lookback-sessions", type=int, default=20)
    result.add_argument("--rvol-quantiles", type=float, nargs="+", default=(0.2, 0.4, 0.6, 0.8))
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", default="All five-minute wickless <=4: time-of-day RVOL20 and body trailing")
    result.add_argument("--overwrite", action="store_true")
    result.add_argument("--include-incomplete-sessions", action="store_true")
    return result


def parse_config(args: argparse.Namespace) -> RelativeVolumeConfig:
    if not (args.analysis_start <= args.development_end < args.analysis_end):
        raise SystemExit("Expected analysis-start <= development-end < analysis-end")
    if args.warmup_calendar_days < 1 or args.volume_lookback_sessions < 1:
        raise SystemExit("Warmup days and volume lookback must be positive")
    return RelativeVolumeConfig(
        input=args.input, input_trades=args.input_trades, output_dir=args.output_dir,
        analysis_start=args.analysis_start, development_end=args.development_end,
        analysis_end=args.analysis_end, warmup_calendar_days=args.warmup_calendar_days,
        volume_lookback_sessions=args.volume_lookback_sessions,
        rvol_quantiles=tuple(args.rvol_quantiles), timezone=args.timezone,
        session_start=args.session_start, session_end=args.session_end,
        chunk_size=args.chunk_size, test_name=args.test_name, overwrite=args.overwrite,
        include_incomplete_sessions=args.include_incomplete_sessions,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(parse_config(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
