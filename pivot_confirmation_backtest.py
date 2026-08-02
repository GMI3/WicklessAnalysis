#!/usr/bin/env python3
"""Causal follow-up: enter only after the first favorable pivot is confirmed."""

from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from wickless_backtest import (
    build_daily_volume_cache,
    build_roll_schedule,
    cache_fingerprint,
    classify_pivot,
    clock_timestamp,
    dataframe_to_markdown,
    detect_pivots,
    iter_active_sessions,
    parse_hhmm,
    resample_session,
    trimmed_mean,
)


CANDIDATE_FIELDS = [
    "test_name", "session_date", "timeframe_minutes", "direction", "signal_time",
    "signal_entry_time", "symbol", "signal_open", "signal_high", "signal_low",
    "signal_close", "wick_ticks", "body_ticks", "wait_bars_allowed", "status",
    "first_pivot_type", "first_pivot_time", "confirmation_time", "pivot_price",
    "relation_to_boundary", "confirmation_entry_price",
    "directional_ticks_signal_close_to_confirmation",
]

TRADE_FIELDS = [
    "test_name", "session_date", "month", "timeframe_minutes", "direction",
    "signal_time", "signal_entry_time", "confirmation_entry_time", "symbol",
    "signal_open", "signal_high", "signal_low", "signal_close", "wick_ticks",
    "body_ticks", "pivot_time", "pivot_price", "pivot_confirmation_bars",
    "wait_bars_to_pivot_center", "wait_bars_to_confirmation", "entry_price",
    "signal_to_confirmation_directional_ticks", "horizon_bars_requested",
    "bars_measured", "measurement_end", "forced_close_applied", "end_price",
    "pnl_points", "pnl_ticks", "mfe_points", "mfe_ticks", "mae_points", "mae_ticks",
]


@dataclass(frozen=True)
class ConfirmationConfig:
    input: str
    output_dir: str
    start: str
    end: str
    timeframes: tuple[int, ...]
    wick_ticks: float
    pivot_bars: int
    confirmation_wait_bars: int
    horizons: tuple[int, ...]
    tick_size: float
    timezone: str
    session_start: str
    force_close: str
    session_end: str
    chunk_size: int
    test_name: str
    change_notes: tuple[str, ...]
    overwrite: bool
    include_incomplete_sessions: bool


def summarize(frame: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for key, group in frame.groupby(groups, dropna=False, sort=True):
        keys = key if isinstance(key, tuple) else (key,)
        pnl = group.pnl_ticks.astype(float)
        wins, losses = pnl[pnl > 0], pnl[pnl < 0]
        row = dict(zip(groups, keys))
        row.update({
            "trade_count": len(group),
            "profitable_count": int((pnl > 0).sum()),
            "profitable_rate": float((pnl > 0).mean()),
            "average_pnl_ticks": float(pnl.mean()),
            "median_pnl_ticks": float(pnl.median()),
            "trimmed_10pct_average_pnl_ticks": trimmed_mean(pnl),
            "stddev_pnl_ticks": float(pnl.std(ddof=0)),
            "profit_factor": float(wins.sum() / -losses.sum()) if len(losses) else math.nan,
            "average_mfe_ticks": float(group.mfe_ticks.mean()),
            "median_mfe_ticks": float(group.mfe_ticks.median()),
            "average_mae_ticks": float(group.mae_ticks.mean()),
            "median_mae_ticks": float(group.mae_ticks.median()),
            "mfe_greater_than_mae_rate": float((group.mfe_ticks > group.mae_ticks).mean()),
            "forced_close_rate": float(group.forced_close_applied.mean()),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def diagnostic_outputs(trade_path: Path, candidate_path: Path, output_dir: Path) -> pd.DataFrame:
    trades = pd.read_csv(trade_path)
    candidates = pd.read_csv(candidate_path)
    funnel = candidates.groupby(
        ["timeframe_minutes", "direction", "status"], sort=True
    ).size().rename("candidate_count").reset_index()
    funnel.to_csv(output_dir / "confirmation_funnel.csv", index=False)
    if trades.empty:
        return pd.DataFrame()
    overall = summarize(trades, ["horizon_bars_requested", "timeframe_minutes", "direction"])
    monthly = summarize(trades, ["month", "horizon_bars_requested", "timeframe_minutes", "direction"])
    sessions = summarize(trades, ["session_date", "horizon_bars_requested", "timeframe_minutes", "direction"])
    wick = summarize(trades, ["horizon_bars_requested", "timeframe_minutes", "direction", "wick_ticks"])
    overall.to_csv(output_dir / "confirmation_summary.csv", index=False)
    monthly.to_csv(output_dir / "confirmation_monthly_summary.csv", index=False)
    sessions.to_csv(output_dir / "confirmation_session_summary.csv", index=False)
    wick.to_csv(output_dir / "confirmation_wick_summary.csv", index=False)

    block_rows: list[dict[str, object]] = []
    for keys, group in sessions.groupby(["horizon_bars_requested", "timeframe_minutes", "direction"]):
        horizon, timeframe, direction = keys
        daily = group.average_pnl_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        block_rows.append({
            "horizon_bars_requested": horizon,
            "timeframe_minutes": timeframe,
            "direction": direction,
            "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    pd.DataFrame(block_rows).to_csv(output_dir / "confirmation_session_block_summary.csv", index=False)

    unique_keys = [
        "session_date", "timeframe_minutes", "direction",
        "confirmation_entry_time", "horizon_bars_requested",
    ]
    unique_entries = trades.drop_duplicates(unique_keys).copy()
    unique_summary = summarize(
        unique_entries, ["horizon_bars_requested", "timeframe_minutes", "direction"]
    )
    unique_sessions = summarize(
        unique_entries,
        ["session_date", "horizon_bars_requested", "timeframe_minutes", "direction"],
    )
    unique_block_rows: list[dict[str, object]] = []
    for keys, group in unique_sessions.groupby(
        ["horizon_bars_requested", "timeframe_minutes", "direction"]
    ):
        horizon, timeframe, direction = keys
        daily = group.average_pnl_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        unique_block_rows.append({
            "horizon_bars_requested": horizon,
            "timeframe_minutes": timeframe,
            "direction": direction,
            "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    unique_summary.to_csv(output_dir / "confirmation_unique_entry_summary.csv", index=False)
    pd.DataFrame(unique_block_rows).to_csv(
        output_dir / "confirmation_unique_entry_session_block_summary.csv", index=False
    )
    return overall


def analyze_confirmation_session(
    bars: pd.DataFrame,
    timeframe: int,
    config: ConfirmationConfig,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    if bars.empty:
        return [], []
    pivots = detect_pivots(bars, config.pivot_bars)
    threshold = config.wick_ticks * config.tick_size + 1e-12
    green = (bars.close > bars.open) & ((bars.open - bars.low) <= threshold)
    red = (bars.close < bars.open) & ((bars.high - bars.open) <= threshold)
    force_close = clock_timestamp(str(bars.session_date.iloc[0]), parse_hhmm(config.force_close), config.timezone)
    candidates: list[dict[str, object]] = []
    trades: list[dict[str, object]] = []

    for signal_index in np.flatnonzero((green | red).to_numpy()):
        signal = bars.iloc[signal_index]
        signal_entry_time = signal.bar_close
        if signal_entry_time >= force_close:
            continue
        direction = "long" if bool(green.iloc[signal_index]) else "short"
        relevant_type = "low" if direction == "long" else "high"
        wait_end = min(signal_index + config.confirmation_wait_bars, len(bars) - 1)
        relevant = [
            pivot for pivot in pivots
            if pivot["type"] == relevant_type and signal_index < int(pivot["index"]) <= wait_end
        ]
        first = relevant[0] if relevant else None
        status = "no_relevant_pivot_within_wait"
        relation = "none"
        confirmation_entry_price: float | str = ""
        confirmation_time = ""
        directional_to_confirmation: float | str = ""
        if first:
            relation, success, breach = classify_pivot(
                direction, relevant_type, float(first["price"]), float(signal.low), float(signal.high)
            )
            confirmation_index = int(first["confirmation_index"])
            confirmation_time_value = bars.iloc[confirmation_index].bar_close
            confirmation_time = confirmation_time_value.isoformat()
            confirmation_entry_price = float(bars.iloc[confirmation_index].close)
            directional_to_confirmation = (
                (confirmation_entry_price - float(signal.close)) / config.tick_size
                * (1 if direction == "long" else -1)
            )
            if not success:
                status = "first_pivot_breached_boundary"
            elif confirmation_time_value >= force_close:
                status = "favorable_confirmation_too_late"
            else:
                status = "confirmed_favorable"
                has_measurement_bar = any(
                    bars.iloc[index].bar_close <= force_close
                    for index in range(confirmation_index + 1, len(bars))
                )
                if not has_measurement_bar:
                    status = "confirmed_favorable_no_measurement_bar"
        candidates.append({
            "test_name": config.test_name,
            "session_date": signal.session_date,
            "timeframe_minutes": timeframe,
            "direction": direction,
            "signal_time": signal.bar_start.isoformat(),
            "signal_entry_time": signal_entry_time.isoformat(),
            "symbol": signal.symbol,
            "signal_open": signal.open, "signal_high": signal.high,
            "signal_low": signal.low, "signal_close": signal.close,
            "wick_ticks": (signal.open - signal.low) / config.tick_size if direction == "long" else (signal.high - signal.open) / config.tick_size,
            "body_ticks": abs(float(signal.close) - float(signal.open)) / config.tick_size,
            "wait_bars_allowed": config.confirmation_wait_bars,
            "status": status,
            "first_pivot_type": first["type"] if first else "",
            "first_pivot_time": bars.iloc[int(first["index"])].bar_start.isoformat() if first else "",
            "confirmation_time": confirmation_time,
            "pivot_price": float(first["price"]) if first else "",
            "relation_to_boundary": relation,
            "confirmation_entry_price": confirmation_entry_price,
            "directional_ticks_signal_close_to_confirmation": directional_to_confirmation,
        })
        if status != "confirmed_favorable" or not first:
            continue

        confirmation_index = int(first["confirmation_index"])
        entry = float(bars.iloc[confirmation_index].close)
        for horizon in config.horizons:
            requested_end = confirmation_index + horizon
            possible = [
                index for index in range(confirmation_index + 1, min(requested_end, len(bars) - 1) + 1)
                if bars.iloc[index].bar_close <= force_close
            ]
            if not possible:
                continue
            end_index = possible[-1]
            path = bars.iloc[confirmation_index + 1:end_index + 1]
            end_price = float(bars.iloc[end_index].close)
            if direction == "long":
                pnl = end_price - entry
                mfe = max(0.0, float(path.high.max()) - entry)
                mae = max(0.0, entry - float(path.low.min()))
            else:
                pnl = entry - end_price
                mfe = max(0.0, entry - float(path.low.min()))
                mae = max(0.0, float(path.high.max()) - entry)
            trades.append({
                "test_name": config.test_name,
                "session_date": signal.session_date,
                "month": str(signal.session_date)[:7],
                "timeframe_minutes": timeframe,
                "direction": direction,
                "signal_time": signal.bar_start.isoformat(),
                "signal_entry_time": signal_entry_time.isoformat(),
                "confirmation_entry_time": bars.iloc[confirmation_index].bar_close.isoformat(),
                "symbol": signal.symbol,
                "signal_open": signal.open, "signal_high": signal.high,
                "signal_low": signal.low, "signal_close": signal.close,
                "wick_ticks": candidates[-1]["wick_ticks"],
                "body_ticks": candidates[-1]["body_ticks"],
                "pivot_time": bars.iloc[int(first["index"])].bar_start.isoformat(),
                "pivot_price": float(first["price"]),
                "pivot_confirmation_bars": config.pivot_bars,
                "wait_bars_to_pivot_center": int(first["index"]) - signal_index,
                "wait_bars_to_confirmation": confirmation_index - signal_index,
                "entry_price": entry,
                "signal_to_confirmation_directional_ticks": directional_to_confirmation,
                "horizon_bars_requested": horizon,
                "bars_measured": len(path),
                "measurement_end": bars.iloc[end_index].bar_close.isoformat(),
                "forced_close_applied": int(requested_end > end_index),
                "end_price": end_price,
                "pnl_points": pnl, "pnl_ticks": pnl / config.tick_size,
                "mfe_points": mfe, "mfe_ticks": mfe / config.tick_size,
                "mae_points": mae, "mae_ticks": mae / config.tick_size,
            })
    return candidates, trades


def append_report(config: ConfirmationConfig, summary: pd.DataFrame, output_dir: Path) -> None:
    path = Path("backtest_result.md")
    lines = [f"## {config.test_name}", "", f"Run time: `{datetime.now().astimezone().isoformat(timespec='seconds')}`", "",
             "### Configuration", ""]
    for key, value in asdict(config).items():
        if key != "change_notes":
            lines.append(f"- `{key}`: `{value}`")
    lines += ["", "### Changes for this test", ""]
    lines.extend(f"- {note}" for note in config.change_notes)
    lines += ["", "### Causal entry rule", "",
              "For each wickless signal, inspect the first relevant pivot center within the configured wait. "
              "Trade only when that first pivot is a higher low for longs or lower high for shorts. "
              "Entry is the close of the bar that supplies the final right-side confirmation; movement on that bar is excluded.",
              "", "### Results", ""]
    lines.append(dataframe_to_markdown(summary) if not summary.empty else "No eligible confirmation trades were found.")
    lines += ["", "### Output files", "", f"Outputs are under `{output_dir}`.", ""]
    with path.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def validate(args: argparse.Namespace) -> ConfirmationConfig:
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(f"Input file does not exist: {input_path}")
    if date.fromisoformat(args.start) > date.fromisoformat(args.end):
        raise SystemExit("--start must be on or before --end")
    if any(value < 1 for value in [args.pivot_bars, args.confirmation_wait_bars, *args.horizons]):
        raise SystemExit("pivot bars, confirmation wait, and horizons must be positive")
    if any(tf not in {1, 2, 5, 15, 60} for tf in args.timeframes):
        raise SystemExit("unsupported timeframe")
    return ConfirmationConfig(
        input=str(input_path), output_dir=str(Path(args.output_dir)), start=args.start, end=args.end,
        timeframes=tuple(sorted(set(args.timeframes))), wick_ticks=args.wick_ticks,
        pivot_bars=args.pivot_bars, confirmation_wait_bars=args.confirmation_wait_bars,
        horizons=tuple(sorted(set(args.horizons))), tick_size=args.tick_size, timezone=args.timezone,
        session_start=args.session_start, force_close=args.force_close, session_end=args.session_end,
        chunk_size=args.chunk_size, test_name=args.test_name, change_notes=tuple(args.change_note or ()),
        overwrite=args.overwrite, include_incomplete_sessions=args.include_incomplete_sessions,
    )


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--start", required=True)
    result.add_argument("--end", required=True)
    result.add_argument("--timeframes", nargs="+", type=int, default=[1, 2, 5])
    result.add_argument("--wick-ticks", required=True, type=float)
    result.add_argument("--pivot-bars", required=True, type=int)
    result.add_argument("--confirmation-wait-bars", required=True, type=int)
    result.add_argument("--horizons", nargs="+", required=True, type=int)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--force-close", default="15:45")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", required=True)
    result.add_argument("--change-note", action="append")
    result.add_argument("--overwrite", action="store_true")
    result.add_argument("--include-incomplete-sessions", action="store_true")
    return result


def run(config: ConfirmationConfig) -> None:
    input_path, output_dir = Path(config.input), Path(config.output_dir)
    protected = {"confirmation_candidates.csv", "confirmation_trades.csv", "confirmation_summary.csv"}
    existing = [path for path in output_dir.glob("*") if path.name in protected]
    if existing and not config.overwrite:
        raise SystemExit("Confirmation outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = output_dir.parent / ".cache"
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily = build_daily_volume_cache(
        input_path, cache_dir / f"daily_volume_{fingerprint}.csv",
        cache_dir / f"daily_volume_{fingerprint}.json", config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    )
    schedule = build_roll_schedule(daily)
    schedule.to_csv(output_dir / "roll_schedule.csv", index=False)
    source_last_session = str(daily.session_date.max())
    candidate_path = output_dir / "confirmation_candidates.csv"
    trade_path = output_dir / "confirmation_trades.csv"
    quality: list[dict[str, object]] = []
    processed = excluded = 0
    with candidate_path.open("w", newline="", encoding="utf-8") as cf, \
         trade_path.open("w", newline="", encoding="utf-8") as tf:
        candidate_writer = csv.DictWriter(cf, fieldnames=CANDIDATE_FIELDS)
        trade_writer = csv.DictWriter(tf, fieldnames=TRADE_FIELDS)
        candidate_writer.writeheader(); trade_writer.writeheader()
        for session_day, minute_bars in iter_active_sessions(
            input_path, schedule, config.start, config.end, config.timezone,
            parse_hhmm(config.session_start), config.chunk_size,
        ):
            latest = minute_bars.ts_event.max().tz_convert(config.timezone)
            session_end = clock_timestamp(session_day, parse_hhmm(config.session_end), config.timezone)
            complete = session_day < source_last_session or latest + pd.Timedelta(minutes=1) >= session_end
            include = complete or config.include_incomplete_sessions
            quality.append({"session_date": session_day, "latest_active_contract_bar": latest.isoformat(),
                            "complete": int(complete), "included": int(include)})
            if not include:
                excluded += 1
                continue
            processed += 1
            for timeframe in config.timeframes:
                bars = resample_session(
                    minute_bars, timeframe, config.timezone,
                    parse_hhmm(config.session_start), parse_hhmm(config.session_end),
                )
                candidates, trades = analyze_confirmation_session(bars, timeframe, config)
                candidate_writer.writerows(candidates); trade_writer.writerows(trades)
            if processed % 100 == 0:
                print(f"Processed {processed} sessions")
    pd.DataFrame(quality).to_csv(output_dir / "session_quality.csv", index=False)
    summary = diagnostic_outputs(trade_path, candidate_path, output_dir)
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    append_report(config, summary, output_dir)
    print(f"Processed {processed} complete sessions; excluded {excluded}. Results: {output_dir}")


def main(argv: Sequence[str] | None = None) -> int:
    config = validate(parser().parse_args(argv))
    run(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
