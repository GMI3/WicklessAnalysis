#!/usr/bin/env python3
"""Compare five-minute wickless signals with causal live higher-timeframe direction."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Sequence

import pandas as pd

from five_minute_markout import summarize
from wickless_backtest import (
    build_daily_volume_cache,
    build_roll_schedule,
    cache_fingerprint,
    dataframe_to_markdown,
    iter_active_sessions,
    parse_hhmm,
    resample_session,
)


@dataclass(frozen=True)
class AlignmentConfig:
    input: str
    markout_sources: tuple[str, ...]
    output_dir: str
    maximum_wick_ticks: float
    horizon_bars: int
    tick_size: float
    timezone: str
    session_start: str
    session_end: str
    timeframes: tuple[int, ...]
    chunk_size: int
    test_name: str
    change_notes: tuple[str, ...]
    overwrite: bool


def parse_markout_source(value: str) -> tuple[str, Path]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("markout source must be LABEL=PATH")
    label, raw_path = value.split("=", 1)
    label = label.strip()
    path = Path(raw_path.strip())
    if not label or not path.is_file():
        raise argparse.ArgumentTypeError(f"invalid markout source: {value!r}")
    return label, path


def timeframe_label(minutes: int, session_minutes: int) -> str:
    if minutes == session_minutes:
        return "daily"
    return f"{minutes // 60}h" if minutes % 60 == 0 else f"{minutes}m"


def classify_alignment(signal_direction: str, current_direction: str) -> str:
    if current_direction == "neutral":
        return "neutral"
    if (signal_direction == "long" and current_direction == "green") or (
        signal_direction == "short" and current_direction == "red"
    ):
        return "with"
    return "against"


def live_direction(signal_close: float, higher_timeframe_open: float) -> str:
    if signal_close > higher_timeframe_open + 1e-12:
        return "green"
    if signal_close < higher_timeframe_open - 1e-12:
        return "red"
    return "neutral"


def add_context_for_session(
    markouts: pd.DataFrame,
    five_minute_bars: pd.DataFrame,
    timeframes: Sequence[int],
    session_minutes: int,
    tick_size: float,
) -> list[dict[str, object]]:
    if markouts.empty or five_minute_bars.empty:
        return []
    bars = five_minute_bars.copy()
    bars["signal_ns"] = pd.to_datetime(bars.bar_start, utc=True).astype("int64")
    bar_by_time = bars.set_index("signal_ns", drop=False)
    session_open = bars.iloc[0].bar_start - pd.Timedelta(minutes=int(bars.iloc[0].bucket) * 5)
    rows: list[dict[str, object]] = []
    all_timeframes = [*timeframes, session_minutes]

    open_maps: dict[int, dict[int, float]] = {}
    for minutes in all_timeframes:
        bucket = (bars.bucket.astype(int) * 5) // minutes
        open_maps[minutes] = bars.assign(_htf_bucket=bucket).groupby("_htf_bucket").open.first().to_dict()

    for _, signal in markouts.iterrows():
        signal_ns = int(signal["_signal_ns"])
        if signal_ns not in bar_by_time.index:
            raise ValueError(f"signal bar was not found in the active contract session: {signal.signal_time}")
        bar = bar_by_time.loc[signal_ns]
        if isinstance(bar, pd.DataFrame):
            bar = bar.iloc[0]
        elapsed_minutes = int(bar.bucket) * 5
        for minutes in all_timeframes:
            htf_bucket = elapsed_minutes // minutes
            htf_open = float(open_maps[minutes][htf_bucket])
            current_direction = live_direction(float(signal.signal_close), htf_open)
            row = signal.drop(labels=["_signal_ns"]).to_dict()
            row.update({
                "higher_timeframe": timeframe_label(minutes, session_minutes),
                "higher_timeframe_minutes": minutes,
                "higher_timeframe_bar_start": (
                    session_open + pd.Timedelta(minutes=htf_bucket * minutes)
                ).isoformat(),
                "higher_timeframe_open": htf_open,
                "live_higher_timeframe_price": float(signal.signal_close),
                "live_higher_timeframe_move_ticks": (float(signal.signal_close) - htf_open) / tick_size,
                "live_higher_timeframe_direction": current_direction,
                "alignment": classify_alignment(str(signal.direction), current_direction),
            })
            rows.append(row)
    return rows


def comparison_table(summary: pd.DataFrame) -> pd.DataFrame:
    metrics = {
        "observation_count": "observations",
        "profitable_rate": "profitable_rate",
        "average_directional_cumulative_close_ticks": "average_ticks",
        "median_directional_cumulative_close_ticks": "median_ticks",
        "trimmed_10pct_average_directional_close_ticks": "trimmed_average_ticks",
        "profit_factor": "profit_factor",
    }
    keys = ["analysis_period", "higher_timeframe", "higher_timeframe_minutes", "direction"]
    selected = summary[summary.alignment.isin(["with", "against"])].copy()
    pieces: list[pd.DataFrame] = []
    for metric, short_name in metrics.items():
        pivot = selected.pivot(index=keys, columns="alignment", values=metric).reset_index()
        pivot.rename(columns={"with": f"with_{short_name}", "against": f"against_{short_name}"}, inplace=True)
        pieces.append(pivot)
    result = pieces[0]
    for piece in pieces[1:]:
        result = result.merge(piece, on=keys, how="outer")
    result["with_minus_against_average_ticks"] = result.with_average_ticks - result.against_average_ticks
    result["with_minus_against_profitable_rate"] = result.with_profitable_rate - result.against_profitable_rate
    return result.sort_values(keys).reset_index(drop=True)


def session_cluster_summary(session_summary: pd.DataFrame) -> pd.DataFrame:
    keys = ["analysis_period", "higher_timeframe", "higher_timeframe_minutes", "direction", "alignment"]
    rows: list[dict[str, object]] = []
    for group_keys, group in session_summary.groupby(keys, sort=True):
        daily = group.average_directional_cumulative_close_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        row = dict(zip(keys, group_keys))
        row.update({
            "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_directional_ticks": mean,
            "median_session_mean_directional_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
        rows.append(row)
    return pd.DataFrame(rows)


def paired_session_comparison(session_summary: pd.DataFrame) -> pd.DataFrame:
    """Compare with versus against on sessions containing both classifications."""
    keys = ["analysis_period", "higher_timeframe", "higher_timeframe_minutes", "direction"]
    rows: list[dict[str, object]] = []
    selected = session_summary[session_summary.alignment.isin(["with", "against"])]
    for group_keys, group in selected.groupby(keys, sort=True):
        pivot = group.pivot(
            index="session_date", columns="alignment",
            values="average_directional_cumulative_close_ticks",
        ).dropna(subset=["with", "against"])
        differences = pivot["with"].astype(float) - pivot["against"].astype(float)
        count = len(differences)
        error = float(differences.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(differences.mean()) if count else math.nan
        row = dict(zip(keys, group_keys))
        row.update({
            "paired_session_count": count,
            "with_better_session_rate": float((differences > 0).mean()) if count else math.nan,
            "average_with_minus_against_session_ticks": mean,
            "median_with_minus_against_session_ticks": float(differences.median()) if count else math.nan,
            "paired_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
        rows.append(row)
    return pd.DataFrame(rows)


def append_report(config: AlignmentConfig, comparison: pd.DataFrame) -> None:
    display_columns = [
        "analysis_period", "higher_timeframe", "direction", "with_observations",
        "against_observations", "with_profitable_rate", "against_profitable_rate",
        "with_average_ticks", "against_average_ticks", "with_minus_against_average_ticks",
        "with_median_ticks", "against_median_ticks", "with_trimmed_average_ticks",
        "against_trimmed_average_ticks", "with_profit_factor", "against_profit_factor",
    ]
    lines = [
        f"## {config.test_name}", "",
        f"Run time: `{datetime.now().astimezone().isoformat(timespec='seconds')}`", "",
        "### Configuration", "",
    ]
    for key, value in asdict(config).items():
        if key != "change_notes":
            lines.append(f"- `{key}`: `{value}`")
    lines += ["", "### Changes for this test", ""]
    lines.extend(f"- {note}" for note in config.change_notes)
    lines += [
        "", "### Measurement", "",
        "Each higher-timeframe candle is aligned to the 17:00 Chicago futures-session open. "
        "Direction is measured causally using the higher-timeframe open and the five-minute signal close. "
        "The higher-timeframe candle containing the signal is used, including when the signal closes exactly "
        "on a higher-timeframe boundary. Equal prices are neutral. Outcomes remain the exact next two five-minute bars.",
        "", "### With-versus-against results", "",
        dataframe_to_markdown(comparison[display_columns]), "",
        "### Output files", "", f"Outputs are under `{config.output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def run(config: AlignmentConfig) -> None:
    output_dir = Path(config.output_dir)
    protected = {
        "higher_timeframe_alignment_markouts.csv", "alignment_summary.csv",
        "alignment_comparison.csv", "alignment_paired_session_comparison.csv",
    }
    if any(path.name in protected for path in output_dir.glob("*")) and not config.overwrite:
        raise SystemExit("Alignment outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)

    selected_parts: list[pd.DataFrame] = []
    for source_spec in config.markout_sources:
        label, source = parse_markout_source(source_spec)
        frame = pd.read_csv(source)
        frame = frame[
            (frame.wick_ticks <= config.maximum_wick_ticks + 1e-9)
            & (frame.horizon_bars == config.horizon_bars)
        ].copy()
        frame["analysis_period"] = label
        selected_parts.append(frame)
    selected = pd.concat(selected_parts, ignore_index=True)
    selected["_signal_ns"] = pd.to_datetime(selected.signal_time, utc=True).astype("int64")
    selected_by_session = {day: group for day, group in selected.groupby("session_date", sort=True)}

    start, end = str(selected.session_date.min()), str(selected.session_date.max())
    input_path = Path(config.input)
    cache_dir = output_dir.parent / ".cache"
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily = build_daily_volume_cache(
        input_path, cache_dir / f"daily_volume_{fingerprint}.csv",
        cache_dir / f"daily_volume_{fingerprint}.json", config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    )
    schedule = build_roll_schedule(daily)
    session_minutes = (
        (parse_hhmm(config.session_end).hour * 60 + parse_hhmm(config.session_end).minute)
        - (parse_hhmm(config.session_start).hour * 60 + parse_hhmm(config.session_start).minute)
    ) % (24 * 60)
    context_rows: list[dict[str, object]] = []
    processed_signal_sessions = 0
    for session_day, minute_bars in iter_active_sessions(
        input_path, schedule, start, end, config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    ):
        if session_day not in selected_by_session:
            continue
        five = resample_session(
            minute_bars, 5, config.timezone,
            parse_hhmm(config.session_start), parse_hhmm(config.session_end),
        )
        context_rows.extend(add_context_for_session(
            selected_by_session[session_day], five, config.timeframes,
            session_minutes, config.tick_size,
        ))
        processed_signal_sessions += 1
        if processed_signal_sessions % 100 == 0:
            print(f"Processed {processed_signal_sessions} sessions containing selected signals")

    aligned = pd.DataFrame(context_rows)
    expected = len(selected) * (len(config.timeframes) + 1)
    if len(aligned) != expected:
        raise RuntimeError(f"Expected {expected} aligned rows, produced {len(aligned)}")
    group_keys = ["analysis_period", "higher_timeframe", "higher_timeframe_minutes", "direction", "alignment"]
    summary = summarize(aligned, group_keys)
    monthly = summarize(aligned, ["month", *group_keys])
    sessions = summarize(aligned, ["session_date", *group_keys])
    session_clusters = session_cluster_summary(sessions)
    paired_sessions = paired_session_comparison(sessions)
    comparison = comparison_table(summary)
    combined = summarize(
        aligned, ["analysis_period", "higher_timeframe", "higher_timeframe_minutes", "alignment"]
    )
    context_direction = summarize(
        aligned, [
            "analysis_period", "higher_timeframe", "higher_timeframe_minutes",
            "direction", "live_higher_timeframe_direction",
        ]
    )
    context_color_combined = summarize(
        aligned, [
            "analysis_period", "higher_timeframe", "higher_timeframe_minutes",
            "live_higher_timeframe_direction",
        ]
    )

    aligned.to_csv(output_dir / "higher_timeframe_alignment_markouts.csv", index=False)
    summary.to_csv(output_dir / "alignment_summary.csv", index=False)
    comparison.to_csv(output_dir / "alignment_comparison.csv", index=False)
    combined.to_csv(output_dir / "alignment_combined_direction_summary.csv", index=False)
    context_direction.to_csv(output_dir / "higher_timeframe_direction_summary.csv", index=False)
    context_color_combined.to_csv(output_dir / "higher_timeframe_color_combined_summary.csv", index=False)
    monthly.to_csv(output_dir / "alignment_monthly_summary.csv", index=False)
    sessions.to_csv(output_dir / "alignment_session_summary.csv", index=False)
    session_clusters.to_csv(output_dir / "alignment_session_cluster_summary.csv", index=False)
    paired_sessions.to_csv(output_dir / "alignment_paired_session_comparison.csv", index=False)
    schedule[(schedule.session_date >= start) & (schedule.session_date <= end)].to_csv(
        output_dir / "roll_schedule.csv", index=False
    )
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    append_report(config, comparison)
    print(f"Classified {len(selected)} signals into {len(aligned)} timeframe rows. Results: {output_dir}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--markout-source", action="append", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--maximum-wick-ticks", type=float, required=True)
    result.add_argument("--horizon-bars", type=int, required=True)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--timeframes", type=int, nargs="+", default=[60, 120, 240])
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", required=True)
    result.add_argument("--change-note", action="append")
    result.add_argument("--overwrite", action="store_true")
    return result


def validate(args: argparse.Namespace) -> AlignmentConfig:
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(f"Input file does not exist: {input_path}")
    for value in args.markout_source:
        parse_markout_source(value)
    if args.maximum_wick_ticks < 0 or args.horizon_bars < 1 or args.tick_size <= 0:
        raise SystemExit("wick threshold must be nonnegative; horizon and tick size must be positive")
    if any(minutes < 5 or minutes % 5 for minutes in args.timeframes):
        raise SystemExit("higher timeframes must be positive multiples of five minutes")
    return AlignmentConfig(
        input=str(input_path), markout_sources=tuple(args.markout_source),
        output_dir=str(Path(args.output_dir)), maximum_wick_ticks=args.maximum_wick_ticks,
        horizon_bars=args.horizon_bars, tick_size=args.tick_size, timezone=args.timezone,
        session_start=args.session_start, session_end=args.session_end,
        timeframes=tuple(args.timeframes), chunk_size=args.chunk_size,
        test_name=args.test_name, change_notes=tuple(args.change_note or ()), overwrite=args.overwrite,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(validate(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
