#!/usr/bin/env python3
"""Segment wickless markout results into session-aligned time sections."""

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
from wickless_backtest import dataframe_to_markdown, parse_hhmm


@dataclass(frozen=True)
class SectionConfig:
    input_markouts: str
    output_dir: str
    maximum_wick_ticks: float
    horizon_bars: int
    section_minutes: int
    timezone: str
    session_start: str
    session_end: str
    test_name: str
    change_notes: tuple[str, ...]
    overwrite: bool


def clock_minutes(value: str) -> int:
    parsed = parse_hhmm(value)
    return parsed.hour * 60 + parsed.minute


def format_clock(total_minutes: int) -> str:
    normalized = total_minutes % (24 * 60)
    return f"{normalized // 60:02d}:{normalized % 60:02d}"


def assign_session_sections(
    entry_times: pd.Series,
    timezone: str,
    session_start: str,
    session_end: str,
    section_minutes: int,
) -> pd.DataFrame:
    local = pd.to_datetime(entry_times, utc=True).dt.tz_convert(timezone)
    start_minute = clock_minutes(session_start)
    end_minute = clock_minutes(session_end)
    session_length = (end_minute - start_minute) % (24 * 60)
    minute_of_day = local.dt.hour * 60 + local.dt.minute
    offset = (minute_of_day - start_minute) % (24 * 60)
    section_index = (offset // section_minutes).astype(int)
    labels: dict[int, str] = {}
    for index in sorted(section_index.unique()):
        section_start_offset = index * section_minutes
        section_end_offset = min((index + 1) * section_minutes, session_length)
        labels[index] = (
            f"{format_clock(start_minute + section_start_offset)}-"
            f"{format_clock(start_minute + section_end_offset)}"
        )
    return pd.DataFrame({
        "entry_time_chicago": local.astype(str),
        "session_offset_minutes": offset.astype(int),
        "section_order": section_index,
        "time_section": section_index.map(labels),
    }, index=entry_times.index)


def session_block_summary(session_summary: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    groups = ["section_order", "time_section", "direction"]
    for keys, group in session_summary.groupby(groups, sort=True):
        section_order, time_section, direction = keys
        daily = group.average_directional_cumulative_close_ticks.astype(float)
        count = len(daily)
        error = float(daily.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily.mean())
        rows.append({
            "section_order": section_order, "time_section": time_section,
            "direction": direction, "session_count": count,
            "positive_session_rate": float((daily > 0).mean()),
            "average_session_mean_directional_ticks": mean,
            "median_session_mean_directional_ticks": float(daily.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    return pd.DataFrame(rows)


def section_stability_summary(markouts: pd.DataFrame, monthly: pd.DataFrame) -> pd.DataFrame:
    """Combine signal-level uncertainty and month breadth for each time block."""
    rows: list[dict[str, object]] = []
    groups = ["section_order", "time_section", "direction"]
    move_column = "directional_cumulative_close_move_ticks"
    monthly_column = "average_directional_cumulative_close_ticks"
    monthly_groups = {
        keys: group for keys, group in monthly.groupby(groups, sort=True)
    }
    for keys, group in markouts.groupby(groups, sort=True):
        section_order, time_section, direction = keys
        moves = group[move_column].astype(float)
        count = len(moves)
        error = float(moves.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(moves.mean())
        month_means = monthly_groups[keys][monthly_column].astype(float)
        rows.append({
            "section_order": section_order,
            "time_section": time_section,
            "direction": direction,
            "observation_count": count,
            "average_directional_close_ticks": mean,
            "signal_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
            "months_observed": len(month_means),
            "positive_month_count": int((month_means > 0).sum()),
            "positive_month_rate": float((month_means > 0).mean()),
            "median_month_mean_ticks": float(month_means.median()),
        })
    return pd.DataFrame(rows)


def append_report(config: SectionConfig, summary: pd.DataFrame) -> None:
    lines = [f"## {config.test_name}", "", f"Run time: `{datetime.now().astimezone().isoformat(timespec='seconds')}`", "",
             "### Configuration", ""]
    for key, value in asdict(config).items():
        if key != "change_notes":
            lines.append(f"- `{key}`: `{value}`")
    lines += ["", "### Changes for this test", ""]
    lines.extend(f"- {note}" for note in config.change_notes)
    lines += ["", "### Measurement", "",
              "Signals are assigned by entry time to session-aligned sections beginning at 17:00 Chicago time. "
              "The last 15:00-16:00 section is shorter because the futures session ends at 16:00 and entries are capped earlier.",
              "", "### Results", "", dataframe_to_markdown(summary), ""]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def run(config: SectionConfig) -> None:
    source, output_dir = Path(config.input_markouts), Path(config.output_dir)
    if not source.is_file():
        raise SystemExit(f"Input markout file does not exist: {source}")
    protected = {
        "two_hour_markouts.csv", "two_hour_summary.csv",
        "two_hour_session_block_summary.csv", "two_hour_stability_summary.csv",
    }
    if any(path.name in protected for path in output_dir.glob("*")) and not config.overwrite:
        raise SystemExit("Time-section outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)
    markouts = pd.read_csv(source)
    selected = markouts[
        (markouts.wick_ticks <= config.maximum_wick_ticks + 1e-9)
        & (markouts.horizon_bars == config.horizon_bars)
    ].copy()
    sections = assign_session_sections(
        selected.entry_time, config.timezone, config.session_start,
        config.session_end, config.section_minutes,
    )
    selected = pd.concat([selected, sections], axis=1)
    group_columns = ["section_order", "time_section", "direction"]
    overall = summarize(selected, group_columns)
    monthly = summarize(selected, ["month", *group_columns])
    selected["year"] = selected.session_date.astype(str).str[:4].astype(int)
    yearly = summarize(selected, ["year", *group_columns])
    sessions = summarize(selected, ["session_date", *group_columns])
    block = session_block_summary(sessions)
    stability = section_stability_summary(selected, monthly)
    selected.to_csv(output_dir / "two_hour_markouts.csv", index=False)
    overall.to_csv(output_dir / "two_hour_summary.csv", index=False)
    monthly.to_csv(output_dir / "two_hour_monthly_summary.csv", index=False)
    yearly.to_csv(output_dir / "two_hour_yearly_summary.csv", index=False)
    sessions.to_csv(output_dir / "two_hour_session_summary.csv", index=False)
    block.to_csv(output_dir / "two_hour_session_block_summary.csv", index=False)
    stability.to_csv(output_dir / "two_hour_stability_summary.csv", index=False)
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    append_report(config, overall)
    print(f"Selected {len(selected)} markouts across {selected.time_section.nunique()} sections. Results: {output_dir}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input-markouts", required=True); result.add_argument("--output-dir", required=True)
    result.add_argument("--maximum-wick-ticks", required=True, type=float)
    result.add_argument("--horizon-bars", required=True, type=int)
    result.add_argument("--section-minutes", type=int, default=120)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00"); result.add_argument("--session-end", default="16:00")
    result.add_argument("--test-name", required=True); result.add_argument("--change-note", action="append")
    result.add_argument("--overwrite", action="store_true")
    return result


def validate(args: argparse.Namespace) -> SectionConfig:
    if args.maximum_wick_ticks < 0 or args.horizon_bars < 1 or args.section_minutes < 1:
        raise SystemExit("wick threshold must be nonnegative; horizon and section minutes must be positive")
    return SectionConfig(
        input_markouts=args.input_markouts, output_dir=args.output_dir,
        maximum_wick_ticks=args.maximum_wick_ticks, horizon_bars=args.horizon_bars,
        section_minutes=args.section_minutes, timezone=args.timezone,
        session_start=args.session_start, session_end=args.session_end,
        test_name=args.test_name, change_notes=tuple(args.change_note or ()), overwrite=args.overwrite,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(validate(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
