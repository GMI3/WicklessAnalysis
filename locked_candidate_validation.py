#!/usr/bin/env python3
"""Validate the locked B1_R3 long wickless rule on untouched historical data."""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from atr_trailing_analysis import (
    WilderAtrState,
    _minute_arrays,
    add_atr,
    simulate_body_trailing_trade,
    summarize_trades,
)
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
class LockedValidationConfig:
    input: str
    output_dir: str
    analysis_start: str
    analysis_end: str
    warmup_calendar_days: int
    wick_ticks: float
    tick_size: float
    atr_length: int
    body_atr_maximum: float
    volume_lookback_sessions: int
    rvol_minimum_exclusive: float
    rvol_maximum_inclusive: float
    timezone: str
    session_start: str
    force_close: str
    session_end: str
    chunk_size: int
    test_name: str
    overwrite: bool
    include_incomplete_sessions: bool


def candidate_conditions(
    *,
    open_price: float,
    low_price: float,
    close_price: float,
    atr_points: float,
    relative_volume: float,
    tick_size: float,
    maximum_wick_ticks: float,
    maximum_body_atr: float,
    minimum_rvol_exclusive: float,
    maximum_rvol_inclusive: float,
) -> dict[str, bool]:
    green_wickless = (
        close_price > open_price
        and (open_price - low_price) / tick_size <= maximum_wick_ticks + 1e-9
    )
    body_points = close_price - open_price
    body_atr = body_points / atr_points if atr_points > 0 else math.nan
    return {
        "green_wickless": green_wickless,
        "body_atr_pass": math.isfinite(body_atr) and body_atr <= maximum_body_atr,
        "rvol_pass": (
            math.isfinite(relative_volume)
            and relative_volume > minimum_rvol_exclusive
            and relative_volume <= maximum_rvol_inclusive
        ),
    }


def cluster_summary(session_summary: pd.DataFrame) -> pd.DataFrame:
    values = session_summary.average_pnl_ticks.astype(float)
    count = len(values)
    error = float(values.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
    mean = float(values.mean())
    return pd.DataFrame([{
        "session_count": count,
        "positive_session_rate": float((values > 0).mean()),
        "average_session_mean_pnl_ticks": mean,
        "median_session_mean_pnl_ticks": float(values.median()),
        "session_mean_standard_error_ticks": error,
        "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
        "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
    }])


def append_report(
    config: LockedValidationConfig,
    summary: pd.DataFrame,
    yearly: pd.DataFrame,
    cluster: pd.DataFrame,
    funnel: pd.DataFrame,
    output_dir: Path,
) -> None:
    summary_columns = [
        "observation_count", "profitable_rate", "average_pnl_ticks", "median_pnl_ticks",
        "trimmed_10pct_average_pnl_ticks", "profit_factor", "average_pnl_atr_units",
        "trail_activation_rate", "average_holding_minutes", "average_mfe_ticks", "average_mae_ticks",
    ]
    yearly_columns = [
        "year", "observation_count", "profitable_rate", "average_pnl_ticks", "median_pnl_ticks",
        "trimmed_10pct_average_pnl_ticks", "profit_factor",
    ]
    lines = [
        "", "## Locked B1_R3 validation on 2010-2023", "",
        "### Locked rule", "",
        f"- Long five-minute wickless candle with directional wick `<= {config.wick_ticks:g}` ticks.",
        f"- Signal body divided by causal five-minute Wilder ATR({config.atr_length}) `<= {config.body_atr_maximum:.6f}`.",
        f"- Time-of-day RVOL{config.volume_lookback_sessions} `> {config.rvol_minimum_exclusive:.6f}` and `<= {config.rvol_maximum_inclusive:.6f}`.",
        "- Entry at signal close, initial stop at signal low, trail activation and distance of one signal body.",
        f"- One-minute path simulation, conservative original-stop priority, and {config.force_close} Chicago force-close.",
        "- Thresholds were locked from the 2024-2026 interaction analysis and were not changed using this period.",
        "", "### Selection funnel", "", dataframe_to_markdown(funnel),
        "", "### Aggregate result", "", dataframe_to_markdown(summary[summary_columns]),
        "", "### Yearly result", "", dataframe_to_markdown(yearly[yearly_columns]),
        "", "### Session-cluster diagnostic", "", dataframe_to_markdown(cluster),
        "", "### Output files", "", f"Outputs are under `{output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def run(config: LockedValidationConfig) -> None:
    input_path = Path(config.input)
    output_dir = Path(config.output_dir)
    protected = {"locked_candidate_trades.csv", "locked_candidate_summary.csv", "run_config.json"}
    if any((output_dir / name).exists() for name in protected) and not config.overwrite:
        raise SystemExit("Validation outputs already exist; choose a new directory or pass --overwrite")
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
    volume_histories: dict[int, deque[float]] = defaultdict(
        lambda: deque(maxlen=config.volume_lookback_sessions)
    )
    trade_rows: list[dict[str, object]] = []
    quality_rows: list[dict[str, object]] = []
    counts = defaultdict(int)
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
        if bars.empty:
            continue
        bars = add_atr(bars, atr_state)
        force_close_time = clock_timestamp(session_day, parse_hhmm(config.force_close), config.timezone)
        minute_path = _minute_arrays(minute_bars, config.timezone)
        pending_volumes: list[tuple[int, float]] = []

        for signal in bars.itertuples(index=False):
            bucket = int(signal.bucket)
            volume = float(signal.volume)
            history = volume_histories[bucket]
            baseline = sum(history) / len(history) if len(history) == config.volume_lookback_sessions else math.nan
            relative_volume = volume / baseline if math.isfinite(baseline) and baseline > 0 else math.nan
            pending_volumes.append((bucket, volume))
            if session_day < config.analysis_start or signal.bar_close >= force_close_time:
                continue

            conditions = candidate_conditions(
                open_price=float(signal.open), low_price=float(signal.low), close_price=float(signal.close),
                atr_points=float(signal.atr_points), relative_volume=relative_volume,
                tick_size=config.tick_size, maximum_wick_ticks=config.wick_ticks,
                maximum_body_atr=config.body_atr_maximum,
                minimum_rvol_exclusive=config.rvol_minimum_exclusive,
                maximum_rvol_inclusive=config.rvol_maximum_inclusive,
            )
            if not conditions["green_wickless"]:
                continue
            counts["green_wickless_before_1545"] += 1
            if not math.isfinite(float(signal.atr_points)):
                counts["excluded_missing_atr"] += 1
                continue
            counts["with_atr"] += 1
            if not math.isfinite(relative_volume):
                counts["excluded_missing_rvol_baseline"] += 1
                continue
            counts["with_atr_and_rvol"] += 1
            if conditions["body_atr_pass"]:
                counts["body_atr_pass"] += 1
            if conditions["rvol_pass"]:
                counts["rvol_pass"] += 1
            if not (conditions["body_atr_pass"] and conditions["rvol_pass"]):
                continue
            counts["locked_candidate"] += 1

            entry_price = float(signal.close)
            body_points = entry_price - float(signal.open)
            simulated = simulate_body_trailing_trade(
                minute_path, direction="long", entry_time=signal.bar_close,
                force_close_time=force_close_time, entry_price=entry_price,
                initial_stop=float(signal.low), body_points=body_points, tick_size=config.tick_size,
            )
            if simulated is None:
                counts["excluded_no_future_minute"] += 1
                continue
            body_ticks = body_points / config.tick_size
            atr_ticks = float(signal.atr_points) / config.tick_size
            row = {
                "test_name": config.test_name, "session_date": session_day,
                "month": session_day[:7], "year": session_day[:4],
                "analysis_period": "untouched_2010_2023", "direction": "long",
                "signal_time": signal.bar_start.isoformat(), "entry_time": signal.bar_close.isoformat(),
                "symbol": signal.symbol, "signal_open": float(signal.open),
                "signal_high": float(signal.high), "signal_low": float(signal.low),
                "signal_close": entry_price, "signal_volume": int(signal.volume),
                "source_minutes": int(signal.source_minutes),
                "wick_ticks": (float(signal.open) - float(signal.low)) / config.tick_size,
                "body_points": body_points, "body_ticks": body_ticks,
                "initial_stop": float(signal.low),
                "initial_risk_ticks": (entry_price - float(signal.low)) / config.tick_size,
                "atr_length": config.atr_length, "atr_points": float(signal.atr_points),
                "atr_ticks": atr_ticks, "body_atr_ratio": body_ticks / atr_ticks,
                "volume_baseline_20_sessions": baseline,
                "baseline_sample_count": len(history), "relative_volume": relative_volume,
            }
            row.update(simulated)
            row["pnl_atr_units"] = float(row["pnl_ticks"]) / atr_ticks
            row["mfe_atr_units"] = float(row["mfe_ticks"]) / atr_ticks
            row["mae_atr_units"] = float(row["mae_ticks"]) / atr_ticks
            trade_rows.append(row)

        for bucket, volume in pending_volumes:
            volume_histories[bucket].append(volume)
        if processed % 500 == 0:
            print(
                f"Processed {processed} sessions; universe={counts['green_wickless_before_1545']}; "
                f"candidates={counts['locked_candidate']}",
                flush=True,
            )

    if not trade_rows:
        raise RuntimeError("No locked candidate trades were produced")
    trades = pd.DataFrame(trade_rows)
    summary = summarize_trades(trades.assign(rule="locked_B1_R3"), ["rule"])
    monthly = summarize_trades(trades, ["month"])
    yearly = summarize_trades(trades, ["year"])
    sessions = summarize_trades(trades, ["session_date"])
    cluster = cluster_summary(sessions)
    funnel_order = [
        "green_wickless_before_1545", "with_atr", "with_atr_and_rvol",
        "body_atr_pass", "rvol_pass", "locked_candidate", "excluded_missing_atr",
        "excluded_missing_rvol_baseline", "excluded_no_future_minute",
    ]
    funnel = pd.DataFrame([{"stage": stage, "observation_count": counts[stage]} for stage in funnel_order])

    trades.to_csv(output_dir / "locked_candidate_trades.csv", index=False)
    summary.to_csv(output_dir / "locked_candidate_summary.csv", index=False)
    monthly.to_csv(output_dir / "locked_candidate_monthly_summary.csv", index=False)
    yearly.to_csv(output_dir / "locked_candidate_yearly_summary.csv", index=False)
    sessions.to_csv(output_dir / "locked_candidate_session_summary.csv", index=False)
    cluster.to_csv(output_dir / "locked_candidate_session_cluster_summary.csv", index=False)
    funnel.to_csv(output_dir / "selection_funnel.csv", index=False)
    pd.DataFrame(quality_rows).to_csv(output_dir / "session_quality.csv", index=False)
    run_payload = asdict(config) | {
        "processed_sessions_including_warmup": processed,
        "excluded_incomplete_sessions": excluded_sessions,
        "trade_count": len(trades),
    }
    (output_dir / "run_config.json").write_text(json.dumps(run_payload, indent=2), encoding="utf-8")
    append_report(config, summary, yearly, cluster, funnel, output_dir)
    print(f"Completed locked validation with {len(trades)} trades. Results: {output_dir}", flush=True)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--analysis-start", default="2010-06-07")
    result.add_argument("--analysis-end", default="2023-12-31")
    result.add_argument("--warmup-calendar-days", type=int, default=60)
    result.add_argument("--wick-ticks", type=float, default=4.0)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--atr-length", type=int, default=14)
    result.add_argument("--body-atr-maximum", type=float, default=0.24362419804196128)
    result.add_argument("--volume-lookback-sessions", type=int, default=20)
    result.add_argument("--rvol-minimum-exclusive", type=float, default=0.6830348901606055)
    result.add_argument("--rvol-maximum-inclusive", type=float, default=0.9186746987951806)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--force-close", default="15:45")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", default="Locked B1_R3 long validation on untouched 2010-2023")
    result.add_argument("--overwrite", action="store_true")
    result.add_argument("--include-incomplete-sessions", action="store_true")
    return result


def parse_config(args: argparse.Namespace) -> LockedValidationConfig:
    return LockedValidationConfig(
        input=args.input, output_dir=args.output_dir,
        analysis_start=args.analysis_start, analysis_end=args.analysis_end,
        warmup_calendar_days=args.warmup_calendar_days,
        wick_ticks=args.wick_ticks, tick_size=args.tick_size, atr_length=args.atr_length,
        body_atr_maximum=args.body_atr_maximum,
        volume_lookback_sessions=args.volume_lookback_sessions,
        rvol_minimum_exclusive=args.rvol_minimum_exclusive,
        rvol_maximum_inclusive=args.rvol_maximum_inclusive,
        timezone=args.timezone, session_start=args.session_start,
        force_close=args.force_close, session_end=args.session_end,
        chunk_size=args.chunk_size, test_name=args.test_name,
        overwrite=args.overwrite, include_incomplete_sessions=args.include_incomplete_sessions,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(parse_config(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
