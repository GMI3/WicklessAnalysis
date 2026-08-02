#!/usr/bin/env python3
"""Measure every five-minute wickless signal over each of the next five bars."""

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
    clock_timestamp,
    dataframe_to_markdown,
    iter_active_sessions,
    parse_hhmm,
    resample_session,
    trimmed_mean,
)


SIGNAL_FIELDS = [
    "test_name", "session_date", "direction", "signal_time", "entry_time", "symbol",
    "open", "high", "low", "close", "volume", "wick_ticks", "body_ticks",
    "available_future_bars",
]

MARKOUT_FIELDS = [
    "test_name", "session_date", "month", "direction", "signal_time", "entry_time",
    "symbol", "signal_open", "signal_high", "signal_low", "signal_close", "signal_volume",
    "wick_ticks", "body_ticks", "horizon_bars", "horizon_minutes", "future_bar_start",
    "future_bar_close_time", "future_open", "future_high", "future_low", "future_close",
    "future_volume", "raw_cumulative_close_move_points", "raw_cumulative_close_move_ticks",
    "directional_cumulative_close_move_points", "directional_cumulative_close_move_ticks",
    "individual_bar_close_move_points", "individual_bar_close_move_ticks",
    "directional_individual_bar_close_move_ticks", "cumulative_favorable_price",
    "cumulative_adverse_price", "cumulative_mfe_points", "cumulative_mfe_ticks",
    "cumulative_mae_points", "cumulative_mae_ticks",
]


@dataclass(frozen=True)
class MarkoutConfig:
    input: str
    output_dir: str
    start: str
    end: str
    wick_ticks: float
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


def analyze_bars(bars: pd.DataFrame, config: MarkoutConfig) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    if bars.empty:
        return [], []
    threshold = config.wick_ticks * config.tick_size + 1e-12
    green = (bars.close > bars.open) & ((bars.open - bars.low) <= threshold)
    red = (bars.close < bars.open) & ((bars.high - bars.open) <= threshold)
    force_close = clock_timestamp(str(bars.session_date.iloc[0]), parse_hhmm(config.force_close), config.timezone)
    signals: list[dict[str, object]] = []
    markouts: list[dict[str, object]] = []

    for signal_index in np.flatnonzero((green | red).to_numpy()):
        signal = bars.iloc[signal_index]
        entry_time = signal.bar_close
        if entry_time >= force_close:
            continue
        direction = "long" if bool(green.iloc[signal_index]) else "short"
        available: list[int] = []
        for horizon in range(1, 6):
            future_index = signal_index + horizon
            if future_index >= len(bars):
                break
            future = bars.iloc[future_index]
            if int(future.bucket) != int(signal.bucket) + horizon:
                break
            if future.bar_close > force_close:
                break
            available.append(horizon)
        signals.append({
            "test_name": config.test_name,
            "session_date": signal.session_date,
            "direction": direction,
            "signal_time": signal.bar_start.isoformat(),
            "entry_time": entry_time.isoformat(),
            "symbol": signal.symbol,
            "open": signal.open, "high": signal.high, "low": signal.low, "close": signal.close,
            "volume": int(signal.volume),
            "wick_ticks": (signal.open - signal.low) / config.tick_size if direction == "long" else (signal.high - signal.open) / config.tick_size,
            "body_ticks": abs(float(signal.close) - float(signal.open)) / config.tick_size,
            "available_future_bars": max(available, default=0),
        })
        entry = float(signal.close)
        previous_close = entry
        for horizon in available:
            future_index = signal_index + horizon
            future = bars.iloc[future_index]
            path = bars.iloc[signal_index + 1:future_index + 1]
            raw_move = float(future.close) - entry
            individual_move = float(future.close) - previous_close
            sign = 1 if direction == "long" else -1
            if direction == "long":
                favorable_price = float(path.high.max())
                adverse_price = float(path.low.min())
                mfe = max(0.0, favorable_price - entry)
                mae = max(0.0, entry - adverse_price)
            else:
                favorable_price = float(path.low.min())
                adverse_price = float(path.high.max())
                mfe = max(0.0, entry - favorable_price)
                mae = max(0.0, adverse_price - entry)
            markouts.append({
                "test_name": config.test_name,
                "session_date": signal.session_date,
                "month": str(signal.session_date)[:7],
                "direction": direction,
                "signal_time": signal.bar_start.isoformat(),
                "entry_time": entry_time.isoformat(),
                "symbol": signal.symbol,
                "signal_open": signal.open, "signal_high": signal.high,
                "signal_low": signal.low, "signal_close": signal.close,
                "signal_volume": int(signal.volume),
                "wick_ticks": signals[-1]["wick_ticks"], "body_ticks": signals[-1]["body_ticks"],
                "horizon_bars": horizon, "horizon_minutes": horizon * 5,
                "future_bar_start": future.bar_start.isoformat(),
                "future_bar_close_time": future.bar_close.isoformat(),
                "future_open": future.open, "future_high": future.high,
                "future_low": future.low, "future_close": future.close,
                "future_volume": int(future.volume),
                "raw_cumulative_close_move_points": raw_move,
                "raw_cumulative_close_move_ticks": raw_move / config.tick_size,
                "directional_cumulative_close_move_points": raw_move * sign,
                "directional_cumulative_close_move_ticks": raw_move / config.tick_size * sign,
                "individual_bar_close_move_points": individual_move,
                "individual_bar_close_move_ticks": individual_move / config.tick_size,
                "directional_individual_bar_close_move_ticks": individual_move / config.tick_size * sign,
                "cumulative_favorable_price": favorable_price,
                "cumulative_adverse_price": adverse_price,
                "cumulative_mfe_points": mfe, "cumulative_mfe_ticks": mfe / config.tick_size,
                "cumulative_mae_points": mae, "cumulative_mae_ticks": mae / config.tick_size,
            })
            previous_close = float(future.close)
    return signals, markouts


def summarize(frame: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for key, group in frame.groupby(groups, dropna=False, sort=True):
        keys = key if isinstance(key, tuple) else (key,)
        pnl = group.directional_cumulative_close_move_ticks.astype(float)
        individual = group.directional_individual_bar_close_move_ticks.astype(float)
        wins, losses = pnl[pnl > 0], pnl[pnl < 0]
        row = dict(zip(groups, keys))
        row.update({
            "observation_count": len(group),
            "profitable_count": int((pnl > 0).sum()),
            "profitable_rate": float((pnl > 0).mean()),
            "average_directional_cumulative_close_ticks": float(pnl.mean()),
            "median_directional_cumulative_close_ticks": float(pnl.median()),
            "trimmed_10pct_average_directional_close_ticks": trimmed_mean(pnl),
            "stddev_directional_cumulative_close_ticks": float(pnl.std(ddof=0)),
            "profit_factor": float(wins.sum() / -losses.sum()) if len(losses) else math.nan,
            "average_raw_price_move_points": float(group.raw_cumulative_close_move_points.mean()),
            "median_raw_price_move_points": float(group.raw_cumulative_close_move_points.median()),
            "average_individual_bar_directional_ticks": float(individual.mean()),
            "median_individual_bar_directional_ticks": float(individual.median()),
            "average_cumulative_mfe_ticks": float(group.cumulative_mfe_ticks.mean()),
            "median_cumulative_mfe_ticks": float(group.cumulative_mfe_ticks.median()),
            "average_cumulative_mae_ticks": float(group.cumulative_mae_ticks.mean()),
            "median_cumulative_mae_ticks": float(group.cumulative_mae_ticks.median()),
            "mfe_greater_than_mae_rate": float((group.cumulative_mfe_ticks > group.cumulative_mae_ticks).mean()),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def cumulative_threshold_summaries(
    markouts: pd.DataFrame, maximum_threshold: int
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    overall_pieces: list[pd.DataFrame] = []
    monthly_pieces: list[pd.DataFrame] = []
    session_pieces: list[pd.DataFrame] = []
    for threshold in range(maximum_threshold + 1):
        eligible = markouts[markouts.wick_ticks <= threshold + 1e-9]
        overall = summarize(eligible, ["horizon_bars", "horizon_minutes", "direction"])
        monthly = summarize(eligible, ["month", "horizon_bars", "direction"])
        sessions = summarize(eligible, ["session_date", "horizon_bars", "direction"])
        for piece in (overall, monthly, sessions):
            piece.insert(0, "maximum_wick_ticks", threshold)
        overall_pieces.append(overall); monthly_pieces.append(monthly); session_pieces.append(sessions)
    overall_all = pd.concat(overall_pieces, ignore_index=True)
    monthly_all = pd.concat(monthly_pieces, ignore_index=True)
    sessions_all = pd.concat(session_pieces, ignore_index=True)

    block_rows: list[dict[str, object]] = []
    for (threshold, horizon, direction), group in sessions_all.groupby(
        ["maximum_wick_ticks", "horizon_bars", "direction"]
    ):
        daily = group.average_directional_cumulative_close_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        block_rows.append({
            "maximum_wick_ticks": threshold, "horizon_bars": horizon,
            "direction": direction, "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_directional_ticks": mean,
            "median_session_mean_directional_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    return overall_all, monthly_all, pd.DataFrame(block_rows)


def diagnostics(
    markout_path: Path, signal_path: Path, output_dir: Path, maximum_wick_ticks: float
) -> pd.DataFrame:
    markouts = pd.read_csv(markout_path)
    signals = pd.read_csv(signal_path)
    availability = signals.groupby(["direction", "available_future_bars"]).size().rename("signal_count").reset_index()
    availability.to_csv(output_dir / "five_minute_availability.csv", index=False)
    overall = summarize(markouts, ["horizon_bars", "horizon_minutes", "direction"])
    monthly = summarize(markouts, ["month", "horizon_bars", "direction"])
    sessions = summarize(markouts, ["session_date", "horizon_bars", "direction"])
    wick = summarize(markouts, ["horizon_bars", "direction", "wick_ticks"])
    overall.to_csv(output_dir / "five_minute_summary.csv", index=False)
    monthly.to_csv(output_dir / "five_minute_monthly_summary.csv", index=False)
    sessions.to_csv(output_dir / "five_minute_session_summary.csv", index=False)
    wick.to_csv(output_dir / "five_minute_wick_summary.csv", index=False)

    block_rows: list[dict[str, object]] = []
    for (horizon, direction), group in sessions.groupby(["horizon_bars", "direction"]):
        daily = group.average_directional_cumulative_close_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        block_rows.append({
            "horizon_bars": horizon, "direction": direction, "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_directional_ticks": mean,
            "median_session_mean_directional_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    pd.DataFrame(block_rows).to_csv(output_dir / "five_minute_session_block_summary.csv", index=False)
    threshold_overall, threshold_monthly, threshold_block = cumulative_threshold_summaries(
        markouts, int(math.floor(maximum_wick_ticks))
    )
    threshold_overall.to_csv(output_dir / "five_minute_wick_threshold_summary.csv", index=False)
    threshold_monthly.to_csv(output_dir / "five_minute_wick_threshold_monthly_summary.csv", index=False)
    threshold_block.to_csv(output_dir / "five_minute_wick_threshold_session_block_summary.csv", index=False)
    return overall


def append_report(config: MarkoutConfig, summary: pd.DataFrame, output_dir: Path) -> None:
    lines = [f"## {config.test_name}", "", f"Run time: `{datetime.now().astimezone().isoformat(timespec='seconds')}`", "",
             "### Configuration", ""]
    for key, value in asdict(config).items():
        if key != "change_notes":
            lines.append(f"- `{key}`: `{value}`")
    lines += ["", "### Changes for this test", ""]
    lines.extend(f"- {note}" for note in config.change_notes)
    lines += ["", "### Measurement", "",
              "Entry is the five-minute wickless candle close. Horizons 1-5 are exact subsequent five-minute bars; "
              "a horizon is excluded when it would cross 15:45 or a source bar is missing. Positive directional movement "
              "means price rose for longs or fell for shorts. Entry-candle movement is excluded.", "", "### Results", "",
              dataframe_to_markdown(summary), "", "### Output files", "", f"Outputs are under `{output_dir}`.", ""]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def parse_config(args: argparse.Namespace) -> MarkoutConfig:
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(f"Input file does not exist: {input_path}")
    if date.fromisoformat(args.start) > date.fromisoformat(args.end):
        raise SystemExit("--start must be on or before --end")
    if args.wick_ticks < 0 or args.tick_size <= 0 or args.chunk_size < 1:
        raise SystemExit("wick ticks must be nonnegative; tick size and chunk size must be positive")
    return MarkoutConfig(
        input=str(input_path), output_dir=str(Path(args.output_dir)), start=args.start, end=args.end,
        wick_ticks=args.wick_ticks, tick_size=args.tick_size, timezone=args.timezone,
        session_start=args.session_start, force_close=args.force_close, session_end=args.session_end,
        chunk_size=args.chunk_size, test_name=args.test_name, change_notes=tuple(args.change_note or ()),
        overwrite=args.overwrite, include_incomplete_sessions=args.include_incomplete_sessions,
    )


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True); result.add_argument("--output-dir", required=True)
    result.add_argument("--start", required=True); result.add_argument("--end", required=True)
    result.add_argument("--wick-ticks", required=True, type=float)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00"); result.add_argument("--force-close", default="15:45")
    result.add_argument("--session-end", default="16:00"); result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", required=True); result.add_argument("--change-note", action="append")
    result.add_argument("--overwrite", action="store_true"); result.add_argument("--include-incomplete-sessions", action="store_true")
    return result


def run(config: MarkoutConfig) -> None:
    input_path, output_dir = Path(config.input), Path(config.output_dir)
    protected = {"five_minute_signals.csv", "five_minute_markouts.csv", "five_minute_summary.csv"}
    if any(path.name in protected for path in output_dir.glob("*")) and not config.overwrite:
        raise SystemExit("Markout outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = output_dir.parent / ".cache"
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily = build_daily_volume_cache(
        input_path, cache_dir / f"daily_volume_{fingerprint}.csv", cache_dir / f"daily_volume_{fingerprint}.json",
        config.timezone, parse_hhmm(config.session_start), config.chunk_size,
    )
    schedule = build_roll_schedule(daily); schedule.to_csv(output_dir / "roll_schedule.csv", index=False)
    source_last_session = str(daily.session_date.max())
    signal_path, markout_path = output_dir / "five_minute_signals.csv", output_dir / "five_minute_markouts.csv"
    quality: list[dict[str, object]] = []; processed = excluded = 0
    with signal_path.open("w", newline="", encoding="utf-8") as sf, markout_path.open("w", newline="", encoding="utf-8") as mf:
        signal_writer = csv.DictWriter(sf, fieldnames=SIGNAL_FIELDS); markout_writer = csv.DictWriter(mf, fieldnames=MARKOUT_FIELDS)
        signal_writer.writeheader(); markout_writer.writeheader()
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
                excluded += 1; continue
            processed += 1
            bars = resample_session(
                minute_bars, 5, config.timezone, parse_hhmm(config.session_start), parse_hhmm(config.session_end)
            )
            signals, markouts = analyze_bars(bars, config)
            signal_writer.writerows(signals); markout_writer.writerows(markouts)
            if processed % 100 == 0:
                print(f"Processed {processed} sessions")
    pd.DataFrame(quality).to_csv(output_dir / "session_quality.csv", index=False)
    summary = diagnostics(markout_path, signal_path, output_dir, config.wick_ticks)
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    append_report(config, summary, output_dir)
    print(f"Processed {processed} complete sessions; excluded {excluded}. Results: {output_dir}")


def main(argv: Sequence[str] | None = None) -> int:
    run(parse_config(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
