#!/usr/bin/env python3
"""Analyze EMA50 z-score distance for long wickless signals in live red 4h candles."""

from __future__ import annotations

import argparse
import json
import math
from collections import deque
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Hashable, Sequence

import numpy as np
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


ZSCORE_LABELS = (
    "below_-2", "-2_to_-1", "-1_to_0", "0_to_1", "1_to_2", "above_2",
)


@dataclass(frozen=True)
class EmaDistanceConfig:
    input: str
    signal_context: str
    output_dir: str
    maximum_wick_ticks: float
    horizon_bars: int
    timeframes: tuple[int, ...]
    ema_length: int
    standard_deviation_length: int
    tick_size: float
    timezone: str
    session_start: str
    session_end: str
    warmup_calendar_days: int
    chunk_size: int
    test_name: str
    change_notes: tuple[str, ...]
    overwrite: bool


class LiveIndicatorState:
    """Track completed bars while calculating the current bar's live EMA/std."""

    def __init__(self, ema_length: int, standard_deviation_length: int) -> None:
        self.ema_length = ema_length
        self.standard_deviation_length = standard_deviation_length
        self.alpha = 2.0 / (ema_length + 1.0)
        self.completed_closes: deque[float] = deque(maxlen=standard_deviation_length - 1)
        self.completed_bar_count = 0
        self.completed_ema: float | None = None
        self.current_key: Hashable | None = None
        self.current_close: float | None = None

    def _finalize_current(self) -> None:
        if self.current_close is None:
            return
        close = float(self.current_close)
        if self.completed_ema is None:
            self.completed_ema = close
        else:
            self.completed_ema = self.alpha * close + (1.0 - self.alpha) * self.completed_ema
        self.completed_closes.append(close)
        self.completed_bar_count += 1

    def update(self, bar_key: Hashable, live_close: float) -> None:
        if self.current_key is not None and bar_key != self.current_key:
            self._finalize_current()
        if bar_key != self.current_key:
            self.current_key = bar_key
        self.current_close = float(live_close)

    def snapshot(self) -> dict[str, float | bool] | None:
        required_previous = self.standard_deviation_length - 1
        if (
            self.current_close is None
            or self.completed_ema is None
            or len(self.completed_closes) < required_previous
        ):
            return None
        close = float(self.current_close)
        live_ema = self.alpha * close + (1.0 - self.alpha) * self.completed_ema
        sample = np.fromiter((*self.completed_closes, close), dtype=float)
        rolling_std = float(sample.std(ddof=0))
        distance = close - live_ema
        return {
            "live_ema": live_ema,
            "previous_completed_ema": float(self.completed_ema),
            "ema_change": live_ema - float(self.completed_ema),
            "ema_rising": live_ema > float(self.completed_ema) + 1e-12,
            "price_above_ema": close > live_ema + 1e-12,
            "rolling_std": rolling_std,
            "distance": distance,
            "zscore": distance / rolling_std if rolling_std > 1e-12 else math.nan,
        }


def timeframe_label(minutes: int) -> str:
    return f"{minutes // 60}h" if minutes % 60 == 0 else f"{minutes}m"


def zscore_band(values: pd.Series) -> pd.Series:
    return pd.cut(
        values,
        bins=[-math.inf, -2.0, -1.0, 0.0, 1.0, 2.0, math.inf],
        labels=ZSCORE_LABELS,
        right=False,
        ordered=True,
    ).astype("string")


def ema_state(price_above_ema: bool, ema_rising: bool) -> str:
    if price_above_ema and ema_rising:
        return "uptrend"
    if price_above_ema:
        return "above_ema_not_rising"
    if ema_rising:
        return "below_ema_rising"
    return "below_ema_not_rising"


def correlation_summary(frame: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    outcome = "directional_cumulative_close_move_ticks"
    rows: list[dict[str, object]] = []
    for keys, group in frame.groupby(groups, sort=True, dropna=False):
        key_values = keys if isinstance(keys, tuple) else (keys,)
        valid = group.dropna(subset=["ema_zscore", outcome]).copy()
        zscore = valid.ema_zscore.astype(float)
        result = valid[outcome].astype(float)
        row = dict(zip(groups, key_values))
        row.update({
            "observation_count": len(valid),
            "average_ema_zscore": float(zscore.mean()),
            "median_ema_zscore": float(zscore.median()),
            "pearson_zscore_vs_directional_close_ticks": float(zscore.corr(result, method="pearson")),
            "spearman_zscore_vs_directional_close_ticks": float(
                zscore.rank(method="average").corr(result.rank(method="average"))
            ),
            "pearson_zscore_vs_mfe_ticks": float(zscore.corr(valid.cumulative_mfe_ticks.astype(float))),
            "pearson_zscore_vs_mae_ticks": float(zscore.corr(valid.cumulative_mae_ticks.astype(float))),
            "linear_ticks_per_one_zscore": (
                float(np.cov(zscore, result, ddof=0)[0, 1] / np.var(zscore))
                if len(valid) > 1 and float(np.var(zscore)) > 1e-12 else math.nan
            ),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def build_multi_timeframe_frame(aligned: pd.DataFrame) -> pd.DataFrame:
    identity = ["analysis_period", "session_date", "signal_time", "direction"]
    value_columns = [
        "ema_zscore", "distance_from_ema_ticks", "ema_rising", "price_above_ema", "uptrend",
    ]
    pivot = aligned.pivot(index=identity, columns="indicator_timeframe", values=value_columns)
    pivot.columns = [f"{metric}_{timeframe}" for metric, timeframe in pivot.columns]
    pivot = pivot.reset_index()
    outcomes = aligned.drop_duplicates(identity)[identity + [
        "entry_time", "signal_close", "wick_ticks", "body_ticks",
        "raw_cumulative_close_move_points", "directional_cumulative_close_move_ticks",
        "directional_individual_bar_close_move_ticks", "cumulative_mfe_ticks", "cumulative_mae_ticks",
    ]]
    result = outcomes.merge(pivot, on=identity, how="inner")
    uptrend_columns = [column for column in result if column.startswith("uptrend_")]
    above_columns = [column for column in result if column.startswith("price_above_ema_")]
    zscore_columns = [column for column in result if column.startswith("ema_zscore_")]
    result["uptrend_timeframe_count"] = result[uptrend_columns].astype(int).sum(axis=1)
    result["above_ema_timeframe_count"] = result[above_columns].astype(int).sum(axis=1)
    result["average_ema_zscore_across_timeframes"] = result[zscore_columns].mean(axis=1)
    return result


def append_report(
    config: EmaDistanceConfig,
    correlation: pd.DataFrame,
    trend_summary: pd.DataFrame,
    multitimeframe_summary: pd.DataFrame,
) -> None:
    correlation_columns = [
        "analysis_period", "indicator_timeframe", "observation_count",
        "average_ema_zscore", "pearson_zscore_vs_directional_close_ticks",
        "spearman_zscore_vs_directional_close_ticks", "linear_ticks_per_one_zscore",
    ]
    trend_columns = [
        "analysis_period", "indicator_timeframe", "trend_state", "observation_count",
        "profitable_rate", "average_directional_cumulative_close_ticks",
        "median_directional_cumulative_close_ticks",
        "trimmed_10pct_average_directional_close_ticks", "profit_factor",
    ]
    multi_columns = [
        "analysis_period", "uptrend_timeframe_count", "observation_count", "profitable_rate",
        "average_directional_cumulative_close_ticks", "median_directional_cumulative_close_ticks",
        "trimmed_10pct_average_directional_close_ticks", "profit_factor",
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
        "The signal universe is long five-minute wickless candles with wick <=4 ticks while the causal live "
        "session-aligned four-hour candle is red. At the signal close, the current 5m, 15m, 1h, 2h, and 4h "
        "bars update live. EMA50 uses the prior completed EMA plus the current live close. Rolling standard "
        "deviation uses the previous 49 completed closes plus the current live close with population variance. "
        "Uptrend requires price above the live EMA50 and the live EMA50 above its prior completed value. "
        "The outcome remains the exact next two five-minute bars.",
        "", "### Z-score correlations", "", dataframe_to_markdown(correlation[correlation_columns]),
        "", "### Uptrend versus other states", "", dataframe_to_markdown(trend_summary[trend_columns]),
        "", "### Number of timeframes in uptrend", "", dataframe_to_markdown(multitimeframe_summary[multi_columns]),
        "", "### Output files", "", f"Outputs are under `{config.output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def run(config: EmaDistanceConfig) -> None:
    output_dir = Path(config.output_dir)
    protected = {"ema_distance_markouts.csv", "ema_correlation_summary.csv", "ema_zscore_bin_summary.csv"}
    if any(path.name in protected for path in output_dir.glob("*")) and not config.overwrite:
        raise SystemExit("EMA-distance outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)

    context = pd.read_csv(
        config.signal_context, dtype={"analysis_period": "string"}, low_memory=False,
    )
    selected = context[
        (context.higher_timeframe == "4h")
        & (context.direction == "long")
        & (context.live_higher_timeframe_direction == "red")
        & (context.wick_ticks <= config.maximum_wick_ticks + 1e-9)
        & (context.horizon_bars == config.horizon_bars)
    ].copy()
    selected["signal_ns_int"] = pd.to_datetime(selected.signal_time, utc=True).astype("int64")
    selected_by_time = {int(row.signal_ns_int): row for row in selected.itertuples(index=False)}
    earliest = date.fromisoformat(str(selected.session_date.min()))
    scan_start = (earliest - timedelta(days=config.warmup_calendar_days)).isoformat()
    scan_end = str(selected.session_date.max())

    input_path = Path(config.input)
    cache_dir = output_dir.parent / ".cache"
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily = build_daily_volume_cache(
        input_path, cache_dir / f"daily_volume_{fingerprint}.csv",
        cache_dir / f"daily_volume_{fingerprint}.json", config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    )
    schedule = build_roll_schedule(daily)
    states = {
        minutes: LiveIndicatorState(config.ema_length, config.standard_deviation_length)
        for minutes in config.timeframes
    }
    rows: list[dict[str, object]] = []
    matched: set[int] = set()
    processed_sessions = 0
    for session_day, minute_bars in iter_active_sessions(
        input_path, schedule, scan_start, scan_end, config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    ):
        bars = resample_session(
            minute_bars, 5, config.timezone,
            parse_hhmm(config.session_start), parse_hhmm(config.session_end),
        )
        if bars.empty:
            continue
        bar_times = pd.to_datetime(bars.bar_start, utc=True).astype("int64").to_numpy()
        for bar, signal_ns in zip(bars.itertuples(index=False), bar_times):
            for minutes, state in states.items():
                bucket_key = (session_day, (int(bar.bucket) * 5) // minutes)
                state.update(bucket_key, float(bar.close))
            signal_ns = int(signal_ns)
            if signal_ns not in selected_by_time:
                continue
            signal = selected_by_time[signal_ns]
            if abs(float(signal.signal_close) - float(bar.close)) > 1e-9:
                raise RuntimeError(f"signal/source close mismatch at {signal.signal_time}")
            matched.add(signal_ns)
            signal_dict = signal._asdict()
            signal_dict.pop("signal_ns_int", None)
            for minutes, state in states.items():
                snapshot = state.snapshot()
                if snapshot is None:
                    raise RuntimeError(f"indicator warmup was insufficient at {signal.signal_time}")
                above = bool(snapshot["price_above_ema"])
                rising = bool(snapshot["ema_rising"])
                row = dict(signal_dict)
                row.update({
                    "indicator_timeframe": timeframe_label(minutes),
                    "indicator_timeframe_minutes": minutes,
                    "indicator_bar_start": (
                        bar.bar_start - pd.Timedelta(minutes=(int(bar.bucket) * 5) % minutes)
                    ).isoformat(),
                    "live_ema50": float(snapshot["live_ema"]),
                    "previous_completed_ema50": float(snapshot["previous_completed_ema"]),
                    "ema_change_points": float(snapshot["ema_change"]),
                    "ema_change_ticks": float(snapshot["ema_change"]) / config.tick_size,
                    "ema_rising": int(rising),
                    "price_above_ema": int(above),
                    "uptrend": int(above and rising),
                    "ema_state": ema_state(above, rising),
                    "rolling_close_std50_points": float(snapshot["rolling_std"]),
                    "distance_from_ema_points": float(snapshot["distance"]),
                    "distance_from_ema_ticks": float(snapshot["distance"]) / config.tick_size,
                    "ema_zscore": float(snapshot["zscore"]),
                })
                rows.append(row)
        processed_sessions += 1
        if processed_sessions % 250 == 0:
            print(f"Processed {processed_sessions} sessions")

    if len(matched) != len(selected):
        missing = len(selected) - len(matched)
        raise RuntimeError(f"Failed to match {missing} selected signals to active-contract bars")
    aligned = pd.DataFrame(rows)
    aligned["zscore_band"] = zscore_band(aligned.ema_zscore)
    aligned["trend_state"] = np.where(aligned.uptrend.astype(bool), "uptrend", "not_uptrend")
    aligned["between_minus2_and_zero_std"] = (
        (aligned.ema_zscore >= -2.0) & (aligned.ema_zscore < 0.0)
    )

    correlation = correlation_summary(aligned, ["analysis_period", "indicator_timeframe"])
    correlation_by_trend = correlation_summary(
        aligned, ["analysis_period", "indicator_timeframe", "trend_state"]
    )
    trend_summary = summarize(aligned, ["analysis_period", "indicator_timeframe", "trend_state"])
    detailed_state = summarize(aligned, ["analysis_period", "indicator_timeframe", "ema_state"])
    zscore_summary = summarize(aligned, ["analysis_period", "indicator_timeframe", "zscore_band"])
    core_band_summary = summarize(
        aligned, ["analysis_period", "indicator_timeframe", "between_minus2_and_zero_std"]
    )
    trend_zscore = summarize(
        aligned, ["analysis_period", "indicator_timeframe", "trend_state", "zscore_band"]
    )
    monthly = summarize(
        aligned, ["month", "analysis_period", "indicator_timeframe", "trend_state", "zscore_band"]
    )
    multitimeframe = build_multi_timeframe_frame(aligned)
    multitimeframe_summary = summarize(
        multitimeframe, ["analysis_period", "uptrend_timeframe_count"]
    )

    aligned.to_csv(output_dir / "ema_distance_markouts.csv", index=False)
    correlation.to_csv(output_dir / "ema_correlation_summary.csv", index=False)
    correlation_by_trend.to_csv(output_dir / "ema_correlation_by_trend.csv", index=False)
    trend_summary.to_csv(output_dir / "ema_trend_summary.csv", index=False)
    detailed_state.to_csv(output_dir / "ema_detailed_state_summary.csv", index=False)
    zscore_summary.to_csv(output_dir / "ema_zscore_bin_summary.csv", index=False)
    core_band_summary.to_csv(output_dir / "ema_core_band_summary.csv", index=False)
    trend_zscore.to_csv(output_dir / "ema_trend_zscore_bin_summary.csv", index=False)
    monthly.to_csv(output_dir / "ema_monthly_summary.csv", index=False)
    multitimeframe.to_csv(output_dir / "ema_multitimeframe_markouts.csv", index=False)
    multitimeframe_summary.to_csv(output_dir / "ema_multitimeframe_summary.csv", index=False)
    schedule[(schedule.session_date >= scan_start) & (schedule.session_date <= scan_end)].to_csv(
        output_dir / "roll_schedule.csv", index=False
    )
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    append_report(config, correlation, trend_summary, multitimeframe_summary)
    print(f"Matched {len(selected)} signals into {len(aligned)} timeframe rows. Results: {output_dir}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input", required=True)
    result.add_argument("--signal-context", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--maximum-wick-ticks", type=float, required=True)
    result.add_argument("--horizon-bars", type=int, required=True)
    result.add_argument("--timeframes", type=int, nargs="+", default=[5, 15, 60, 120, 240])
    result.add_argument("--ema-length", type=int, default=50)
    result.add_argument("--standard-deviation-length", type=int, default=50)
    result.add_argument("--tick-size", type=float, default=0.25)
    result.add_argument("--timezone", default="America/Chicago")
    result.add_argument("--session-start", default="17:00")
    result.add_argument("--session-end", default="16:00")
    result.add_argument("--warmup-calendar-days", type=int, default=180)
    result.add_argument("--chunk-size", type=int, default=500_000)
    result.add_argument("--test-name", required=True)
    result.add_argument("--change-note", action="append")
    result.add_argument("--overwrite", action="store_true")
    return result


def validate(args: argparse.Namespace) -> EmaDistanceConfig:
    input_path, signal_context = Path(args.input), Path(args.signal_context)
    if not input_path.is_file() or not signal_context.is_file():
        raise SystemExit("input and signal-context files must exist")
    if (
        args.maximum_wick_ticks < 0 or args.horizon_bars < 1 or args.tick_size <= 0
        or args.ema_length < 2 or args.standard_deviation_length < 2
        or args.warmup_calendar_days < 1
    ):
        raise SystemExit("invalid nonpositive analysis parameter")
    if any(minutes < 5 or minutes % 5 for minutes in args.timeframes):
        raise SystemExit("timeframes must be positive multiples of five minutes")
    return EmaDistanceConfig(
        input=str(input_path), signal_context=str(signal_context),
        output_dir=str(Path(args.output_dir)), maximum_wick_ticks=args.maximum_wick_ticks,
        horizon_bars=args.horizon_bars, timeframes=tuple(args.timeframes),
        ema_length=args.ema_length, standard_deviation_length=args.standard_deviation_length,
        tick_size=args.tick_size, timezone=args.timezone, session_start=args.session_start,
        session_end=args.session_end, warmup_calendar_days=args.warmup_calendar_days,
        chunk_size=args.chunk_size, test_name=args.test_name,
        change_notes=tuple(args.change_note or ()), overwrite=args.overwrite,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(validate(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
