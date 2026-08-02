#!/usr/bin/env python3
"""Analyze wickless NQ candles and their subsequent pivot structure.

The input is a Databento-style OHLCV-1m CSV containing individual NQ
expirations.  A non-back-adjusted continuous series is approximated by rolling
to the next quarterly contract on the session after its completed session
volume first exceeds the current contract's volume.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date, datetime, time
from pathlib import Path
from typing import Iterable, Iterator, Sequence

try:
    import numpy as np
    import pandas as pd
except ImportError as exc:  # pragma: no cover - exercised by users without deps
    raise SystemExit(
        "Missing dependencies. Install them with: pip install -r requirements.txt"
    ) from exc


MONTH_NUMBER = {"H": 3, "M": 6, "U": 9, "Z": 12}
CONTRACT_RE = re.compile(r"^NQ([HMUZ])(\d{1,2})$")
PRICE_COLUMNS = ["open", "high", "low", "close"]
SOURCE_COLUMNS = ["ts_event", "open", "high", "low", "close", "volume", "symbol"]
SIGNAL_FIELDS = [
    "test_name", "session_date", "timeframe_minutes", "direction", "signal_time",
    "entry_time", "symbol", "open", "high", "low", "close", "volume",
    "wick_ticks", "entry_price", "horizon_bars_requested", "bars_measured",
    "measurement_end", "forced_close_applied", "end_price", "pnl_points",
    "pnl_ticks", "mfe_points", "mfe_ticks", "mae_points", "mae_ticks",
    "pivot_high_count", "pivot_low_count", "structure_success_count",
    "structure_success_before_first_breach_count", "boundary_breach_count",
    "first_structure_pivot_time",
    "first_structure_pivot_price", "first_structure_relation",
    "first_boundary_breach_time", "first_boundary_breach_price",
    "pivot_horizon_censored", "no_relevant_pivot",
]
PIVOT_FIELDS = [
    "test_name", "session_date", "timeframe_minutes", "direction", "signal_time",
    "entry_time", "symbol", "pivot_sequence", "pivot_type", "pivot_time",
    "confirmation_time", "pivot_price", "relation_to_wickless_boundary",
    "structure_success", "boundary_breach", "points_from_entry",
    "ticks_from_entry", "direction_adjusted_ticks_from_entry",
    "points_from_previous_pivot", "ticks_from_previous_pivot",
    "points_from_wickless_boundary", "ticks_from_wickless_boundary",
]


@dataclass(frozen=True)
class RunConfig:
    input: str
    output_dir: str
    start: str
    end: str
    timeframes: tuple[int, ...]
    wick_ticks: float
    pivot_bars: int
    horizon_bars: int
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


def parse_hhmm(value: str) -> time:
    try:
        return datetime.strptime(value, "%H:%M").time()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Expected HH:MM, got {value!r}") from exc


def contract_identity(symbol: str, session_year: int) -> tuple[int, int] | None:
    """Return (expiry_year, expiry_month), resolving reused 1-digit year codes."""
    match = CONTRACT_RE.fullmatch(str(symbol))
    if not match:
        return None
    month_code, year_code = match.groups()
    modulus = 10 if len(year_code) == 1 else 100
    suffix = int(year_code)
    candidates = [
        year for year in range(session_year - 10, session_year + 11)
        if year % modulus == suffix
    ]
    # Prefer the future candidate on an equal-distance tie; deferred contracts
    # are commonly present before their expiry year.
    expiry_year = min(candidates, key=lambda year: (abs(year - session_year), year < session_year))
    return expiry_year, MONTH_NUMBER[month_code]


def session_labels(ts: pd.Series, timezone: str, session_start: time) -> pd.Series:
    local = ts.dt.tz_convert(timezone)
    offset_hours = 24 - session_start.hour - session_start.minute / 60
    return (local + pd.to_timedelta(offset_hours, unit="h")).dt.strftime("%Y-%m-%d")


def cache_fingerprint(input_path: Path, timezone: str, session_start: str) -> str:
    stat = input_path.stat()
    payload = f"{input_path.resolve()}|{stat.st_size}|{stat.st_mtime_ns}|{timezone}|{session_start}"
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def build_daily_volume_cache(
    input_path: Path,
    cache_path: Path,
    metadata_path: Path,
    timezone: str,
    session_start: time,
    chunk_size: int,
) -> pd.DataFrame:
    fingerprint = cache_fingerprint(input_path, timezone, session_start.strftime("%H:%M"))
    if cache_path.exists() and metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if metadata.get("fingerprint") == fingerprint:
            return pd.read_csv(cache_path, dtype={"session_date": str, "symbol": str})

    pieces: list[pd.DataFrame] = []
    usecols = ["ts_event", "volume", "symbol"]
    for chunk in pd.read_csv(input_path, usecols=usecols, chunksize=chunk_size):
        chunk["ts_event"] = pd.to_datetime(chunk["ts_event"], utc=True, errors="raise")
        chunk["session_date"] = session_labels(chunk["ts_event"], timezone, session_start)
        grouped = chunk.groupby(["session_date", "symbol"], as_index=False)["volume"].sum()
        pieces.append(grouped)
    daily = pd.concat(pieces, ignore_index=True)
    daily = daily.groupby(["session_date", "symbol"], as_index=False)["volume"].sum()
    identities = [contract_identity(symbol, int(day[:4])) for day, symbol in zip(daily.session_date, daily.symbol)]
    daily["expiry_year"] = [item[0] if item else np.nan for item in identities]
    daily["expiry_month"] = [item[1] if item else np.nan for item in identities]
    daily = daily.dropna(subset=["expiry_year", "expiry_month"]).copy()
    daily[["expiry_year", "expiry_month"]] = daily[["expiry_year", "expiry_month"]].astype(int)
    daily["contract_key"] = daily["expiry_year"] * 12 + daily["expiry_month"]
    daily.sort_values(["session_date", "contract_key"], inplace=True)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    daily.to_csv(cache_path, index=False)
    metadata_path.write_text(json.dumps({"fingerprint": fingerprint}, indent=2), encoding="utf-8")
    return daily


def build_roll_schedule(daily: pd.DataFrame) -> pd.DataFrame:
    """Build a forward-only, next-session-effective quarterly roll schedule."""
    contract_keys = sorted(int(key) for key in daily.contract_key.unique())
    if not contract_keys:
        raise ValueError("No quarterly NQ contract symbols were found in the input")
    next_key = {key: contract_keys[i + 1] if i + 1 < len(contract_keys) else None
                for i, key in enumerate(contract_keys)}
    sessions = sorted(daily.session_date.unique())
    rows_by_session = {
        day: group.set_index("contract_key")
        for day, group in daily.groupby("session_date", sort=True)
    }
    first = rows_by_session[sessions[0]]
    current_key = int(first.sort_values("volume", ascending=False).index[0])
    schedule: list[dict[str, object]] = []

    for day in sessions:
        day_rows = rows_by_session[day]
        if current_key not in day_rows.index:
            later = [key for key in contract_keys if key > current_key and key in day_rows.index]
            if later:
                current_key = min(later)
        if current_key not in day_rows.index:
            continue
        current_row = day_rows.loc[current_key]
        if isinstance(current_row, pd.DataFrame):
            current_row = current_row.sort_values("volume", ascending=False).iloc[0]
        schedule.append({
            "session_date": day,
            "symbol": str(current_row["symbol"]),
            "contract_key": current_key,
            "session_volume": float(current_row["volume"]),
        })

        candidate = next_key.get(current_key)
        if candidate is not None and candidate in day_rows.index:
            candidate_row = day_rows.loc[candidate]
            if isinstance(candidate_row, pd.DataFrame):
                candidate_volume = float(candidate_row["volume"].sum())
            else:
                candidate_volume = float(candidate_row["volume"])
            if candidate_volume > float(current_row["volume"]):
                current_key = candidate  # effective on the next loop/session

    return pd.DataFrame(schedule)


def iter_active_sessions(
    input_path: Path,
    schedule: pd.DataFrame,
    start: str,
    end: str,
    timezone: str,
    session_start: time,
    chunk_size: int,
) -> Iterator[tuple[str, pd.DataFrame]]:
    active_symbol = dict(zip(schedule.session_date.astype(str), schedule.symbol.astype(str)))
    carry = pd.DataFrame()
    dtypes = {"open": float, "high": float, "low": float, "close": float,
              "volume": "int64", "symbol": str}
    for chunk in pd.read_csv(input_path, usecols=SOURCE_COLUMNS, dtype=dtypes, chunksize=chunk_size):
        chunk["ts_event"] = pd.to_datetime(chunk["ts_event"], utc=True, errors="raise")
        chunk["session_date"] = session_labels(chunk["ts_event"], timezone, session_start)
        chunk = chunk[(chunk.session_date >= start) & (chunk.session_date <= end)]
        if chunk.empty:
            continue
        wanted = chunk.session_date.map(active_symbol)
        chunk = chunk[chunk.symbol == wanted]
        if chunk.empty:
            continue
        if not carry.empty:
            chunk = pd.concat([carry, chunk], ignore_index=True)
            carry = pd.DataFrame()
        last_day = str(chunk.session_date.iloc[-1])
        complete = chunk[chunk.session_date != last_day]
        carry = chunk[chunk.session_date == last_day].copy()
        for day, group in complete.groupby("session_date", sort=True):
            yield str(day), group.sort_values("ts_event").reset_index(drop=True)
    if not carry.empty:
        for day, group in carry.groupby("session_date", sort=True):
            yield str(day), group.sort_values("ts_event").reset_index(drop=True)


def resample_session(
    minute_bars: pd.DataFrame,
    timeframe: int,
    timezone: str,
    session_start: time,
    session_end: time,
) -> pd.DataFrame:
    bars = minute_bars.copy()
    bars["local_time"] = bars.ts_event.dt.tz_convert(timezone)
    local_clock = bars.local_time.dt.time
    valid = (local_clock >= session_start) | (local_clock < session_end)
    bars = bars[valid].copy()
    if bars.empty:
        return bars
    session_day = date.fromisoformat(str(bars.session_date.iloc[0]))
    start_day = session_day if session_start < session_end else session_day.fromordinal(session_day.toordinal() - 1)
    start_ts = pd.Timestamp.combine(start_day, session_start).tz_localize(timezone)
    elapsed_minutes = ((bars.local_time - start_ts).dt.total_seconds() // 60).astype(int)
    bars["bucket"] = elapsed_minutes // timeframe
    grouped = bars.groupby("bucket", sort=True).agg(
        ts_event=("ts_event", "first"),
        symbol=("symbol", "first"),
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
        source_minutes=("ts_event", "count"),
    ).reset_index()
    grouped["bar_start"] = [
        start_ts + pd.Timedelta(minutes=int(bucket) * timeframe)
        for bucket in grouped.bucket
    ]
    grouped["bar_close"] = grouped.bar_start + pd.to_timedelta(timeframe, unit="m")
    grouped["session_date"] = str(bars.session_date.iloc[0])
    return grouped


def detect_pivots(bars: pd.DataFrame, n: int) -> list[dict[str, object]]:
    highs = bars.high.to_numpy(dtype=float)
    lows = bars.low.to_numpy(dtype=float)
    pivots: list[dict[str, object]] = []
    for i in range(n, len(bars) - n):
        left_highs, right_highs = highs[i - n:i], highs[i + 1:i + n + 1]
        left_lows, right_lows = lows[i - n:i], lows[i + 1:i + n + 1]
        if np.all(highs[i] > left_highs) and np.all(highs[i] > right_highs):
            pivots.append({"index": i, "type": "high", "price": highs[i], "confirmation_index": i + n})
        if np.all(lows[i] < left_lows) and np.all(lows[i] < right_lows):
            pivots.append({"index": i, "type": "low", "price": lows[i], "confirmation_index": i + n})
    return sorted(pivots, key=lambda item: (int(item["index"]), str(item["type"])))


def clock_timestamp(session_day: str, value: time, timezone: str) -> pd.Timestamp:
    return pd.Timestamp.combine(date.fromisoformat(session_day), value).tz_localize(timezone)


def classify_pivot(
    direction: str, pivot_type: str, pivot_price: float, signal_low: float, signal_high: float
) -> tuple[str, int, int]:
    if direction == "long" and pivot_type == "low":
        relation = "above" if pivot_price > signal_low else "below" if pivot_price < signal_low else "equal"
        return relation, int(relation == "above"), int(relation in {"below", "equal"})
    if direction == "short" and pivot_type == "high":
        relation = "below" if pivot_price < signal_high else "above" if pivot_price > signal_high else "equal"
        return relation, int(relation == "below"), int(relation in {"above", "equal"})
    boundary = signal_low if direction == "long" else signal_high
    relation = "above" if pivot_price > boundary else "below" if pivot_price < boundary else "equal"
    return relation, 0, 0


def analyze_session_timeframe(
    bars: pd.DataFrame,
    timeframe: int,
    config: RunConfig,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    if bars.empty:
        return [], []
    pivots = detect_pivots(bars, config.pivot_bars)
    threshold = config.wick_ticks * config.tick_size + 1e-12
    green = (bars.close > bars.open) & ((bars.open - bars.low) <= threshold)
    red = (bars.close < bars.open) & ((bars.high - bars.open) <= threshold)
    force_close_ts = clock_timestamp(str(bars.session_date.iloc[0]), parse_hhmm(config.force_close), config.timezone)
    session_end_ts = clock_timestamp(str(bars.session_date.iloc[0]), parse_hhmm(config.session_end), config.timezone)
    signal_rows: list[dict[str, object]] = []
    pivot_rows: list[dict[str, object]] = []

    for signal_index in np.flatnonzero((green | red).to_numpy()):
        signal = bars.iloc[signal_index]
        entry_time = signal.bar_close
        if entry_time >= force_close_ts:
            continue
        direction = "long" if bool(green.iloc[signal_index]) else "short"
        horizon_index = min(signal_index + config.horizon_bars, len(bars) - 1)
        measurement_indices = [
            i for i in range(signal_index + 1, horizon_index + 1)
            if bars.iloc[i].bar_close <= force_close_ts
        ]
        if not measurement_indices:
            continue
        end_index = measurement_indices[-1]
        path = bars.iloc[signal_index + 1:end_index + 1]
        entry = float(signal.close)
        end_price = float(bars.iloc[end_index].close)
        if direction == "long":
            pnl = end_price - entry
            mfe = max(0.0, float(path.high.max()) - entry)
            mae = max(0.0, entry - float(path.low.min()))
        else:
            pnl = entry - end_price
            mfe = max(0.0, entry - float(path.low.min()))
            mae = max(0.0, float(path.high.max()) - entry)

        eligible_pivots = [
            pivot for pivot in pivots
            if signal_index < int(pivot["index"]) <= horizon_index
            and bars.iloc[int(pivot["index"])].bar_start < session_end_ts
            and bars.iloc[int(pivot["confirmation_index"])].bar_close <= session_end_ts
        ]
        relevant_type = "low" if direction == "long" else "high"
        relevant = [pivot for pivot in eligible_pivots if pivot["type"] == relevant_type]
        success_count = 0
        success_before_breach_count = 0
        breach_count = 0
        first_relevant = None
        first_breach = None
        previous_pivot_price = entry
        for sequence, pivot in enumerate(eligible_pivots, start=1):
            pivot_index = int(pivot["index"])
            confirmation_index = int(pivot["confirmation_index"])
            pivot_price = float(pivot["price"])
            relation, success, breach = classify_pivot(
                direction, str(pivot["type"]), pivot_price, float(signal.low), float(signal.high)
            )
            if pivot["type"] == relevant_type:
                success_count += success
                if first_breach is None:
                    success_before_breach_count += success
                breach_count += breach
                if first_relevant is None:
                    first_relevant = (pivot, relation)
                if breach and first_breach is None:
                    first_breach = pivot
            boundary = float(signal.low) if direction == "long" else float(signal.high)
            raw_from_entry = pivot_price - entry
            pivot_rows.append({
                "test_name": config.test_name,
                "session_date": signal.session_date,
                "timeframe_minutes": timeframe,
                "direction": direction,
                "signal_time": signal.bar_start.isoformat(),
                "entry_time": entry_time.isoformat(),
                "symbol": signal.symbol,
                "pivot_sequence": sequence,
                "pivot_type": pivot["type"],
                "pivot_time": bars.iloc[pivot_index].bar_start.isoformat(),
                "confirmation_time": bars.iloc[confirmation_index].bar_close.isoformat(),
                "pivot_price": pivot_price,
                "relation_to_wickless_boundary": relation,
                "structure_success": success,
                "boundary_breach": breach,
                "points_from_entry": raw_from_entry,
                "ticks_from_entry": raw_from_entry / config.tick_size,
                "direction_adjusted_ticks_from_entry": (raw_from_entry / config.tick_size) * (1 if direction == "long" else -1),
                "points_from_previous_pivot": pivot_price - previous_pivot_price,
                "ticks_from_previous_pivot": (pivot_price - previous_pivot_price) / config.tick_size,
                "points_from_wickless_boundary": pivot_price - boundary,
                "ticks_from_wickless_boundary": (pivot_price - boundary) / config.tick_size,
            })
            previous_pivot_price = pivot_price

        first_pivot, first_relation = first_relevant if first_relevant else (None, "none")
        pivot_horizon_censored = int(signal_index + config.horizon_bars > len(bars) - 1)
        forced = int(signal_index + config.horizon_bars > end_index)
        signal_rows.append({
            "test_name": config.test_name,
            "session_date": signal.session_date,
            "timeframe_minutes": timeframe,
            "direction": direction,
            "signal_time": signal.bar_start.isoformat(),
            "entry_time": entry_time.isoformat(),
            "symbol": signal.symbol,
            "open": signal.open, "high": signal.high, "low": signal.low, "close": signal.close,
            "volume": int(signal.volume),
            "wick_ticks": (signal.open - signal.low) / config.tick_size if direction == "long" else (signal.high - signal.open) / config.tick_size,
            "entry_price": entry,
            "horizon_bars_requested": config.horizon_bars,
            "bars_measured": len(path),
            "measurement_end": bars.iloc[end_index].bar_close.isoformat(),
            "forced_close_applied": forced,
            "end_price": end_price,
            "pnl_points": pnl, "pnl_ticks": pnl / config.tick_size,
            "mfe_points": mfe, "mfe_ticks": mfe / config.tick_size,
            "mae_points": mae, "mae_ticks": mae / config.tick_size,
            "pivot_high_count": sum(p["type"] == "high" for p in eligible_pivots),
            "pivot_low_count": sum(p["type"] == "low" for p in eligible_pivots),
            "structure_success_count": success_count,
            "structure_success_before_first_breach_count": success_before_breach_count,
            "boundary_breach_count": breach_count,
            "first_structure_pivot_time": bars.iloc[int(first_pivot["index"])].bar_start.isoformat() if first_pivot else "",
            "first_structure_pivot_price": float(first_pivot["price"]) if first_pivot else "",
            "first_structure_relation": first_relation,
            "first_boundary_breach_time": bars.iloc[int(first_breach["index"])].bar_start.isoformat() if first_breach else "",
            "first_boundary_breach_price": float(first_breach["price"]) if first_breach else "",
            "pivot_horizon_censored": pivot_horizon_censored,
            "no_relevant_pivot": int(not relevant),
        })
    return signal_rows, pivot_rows


class SummaryAccumulator:
    NUMERIC = [
        "pnl_ticks", "mfe_ticks", "mae_ticks", "pivot_high_count", "pivot_low_count",
        "structure_success_count", "structure_success_before_first_breach_count",
        "boundary_breach_count", "bars_measured",
    ]

    def __init__(self) -> None:
        self.groups: dict[tuple[int, str], dict[str, float]] = defaultdict(lambda: defaultdict(float))

    def add(self, row: dict[str, object]) -> None:
        group = self.groups[(int(row["timeframe_minutes"]), str(row["direction"]))]
        group["signal_count"] += 1
        pnl = float(row["pnl_ticks"])
        group["profitable_count"] += pnl > 0
        group["losing_count"] += pnl < 0
        group["breakeven_count"] += pnl == 0
        group["first_structure_above_count"] += row["first_structure_relation"] == "above"
        group["first_structure_below_count"] += row["first_structure_relation"] == "below"
        group["first_structure_equal_count"] += row["first_structure_relation"] == "equal"
        group["no_relevant_pivot_count"] += int(row["no_relevant_pivot"])
        group["censored_count"] += int(row["pivot_horizon_censored"])
        group["forced_close_count"] += int(row["forced_close_applied"])
        for field in self.NUMERIC:
            value = float(row[field])
            group[f"sum_{field}"] += value
            group[f"sumsq_{field}"] += value * value

    def rows(self) -> list[dict[str, object]]:
        output = []
        for (timeframe, direction), group in sorted(self.groups.items()):
            count = int(group["signal_count"])
            row: dict[str, object] = {
                "timeframe_minutes": timeframe,
                "direction": direction,
                "signal_count": count,
                "profitable_count": int(group["profitable_count"]),
                "losing_count": int(group["losing_count"]),
                "breakeven_count": int(group["breakeven_count"]),
                "profitable_rate": group["profitable_count"] / count if count else math.nan,
                "no_relevant_pivot_rate": group["no_relevant_pivot_count"] / count if count else math.nan,
                "censored_rate": group["censored_count"] / count if count else math.nan,
                "forced_close_rate": group["forced_close_count"] / count if count else math.nan,
            }
            relevant_count = count - int(group["no_relevant_pivot_count"])
            favorable_relation = "above" if direction == "long" else "below"
            row["first_relevant_pivot_favorable_rate"] = (
                group[f"first_structure_{favorable_relation}_count"] / relevant_count
                if relevant_count else math.nan
            )
            for field in self.NUMERIC:
                mean = group[f"sum_{field}"] / count if count else math.nan
                variance = max(0.0, group[f"sumsq_{field}"] / count - mean * mean) if count else math.nan
                row[f"average_{field}"] = mean
                row[f"stddev_{field}"] = math.sqrt(variance) if count else math.nan
            output.append(row)
        return output


def trimmed_mean(values: pd.Series, fraction: float = 0.10) -> float:
    ordered = np.sort(values.dropna().to_numpy(dtype=float))
    trim = int(len(ordered) * fraction)
    if not len(ordered) or len(ordered) <= 2 * trim:
        return math.nan
    return float(ordered[trim:len(ordered) - trim].mean())


def robust_group_summary(frame: pd.DataFrame, group_columns: list[str]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for key, group in frame.groupby(group_columns, dropna=False, sort=True):
        keys = key if isinstance(key, tuple) else (key,)
        pnl = group.pnl_ticks.astype(float)
        wins = pnl[pnl > 0]
        losses = pnl[pnl < 0]
        row = dict(zip(group_columns, keys))
        row.update({
            "signal_count": len(group),
            "profitable_count": int((pnl > 0).sum()),
            "profitable_rate": float((pnl > 0).mean()),
            "average_pnl_ticks": float(pnl.mean()),
            "median_pnl_ticks": float(pnl.median()),
            "trimmed_10pct_average_pnl_ticks": trimmed_mean(pnl),
            "stddev_pnl_ticks": float(pnl.std(ddof=0)),
            "profit_factor": float(wins.sum() / -losses.sum()) if len(losses) else math.nan,
            "pnl_10th_percentile_ticks": float(pnl.quantile(0.10)),
            "pnl_90th_percentile_ticks": float(pnl.quantile(0.90)),
            "average_mfe_ticks": float(group.mfe_ticks.mean()),
            "median_mfe_ticks": float(group.mfe_ticks.median()),
            "average_mae_ticks": float(group.mae_ticks.mean()),
            "median_mae_ticks": float(group.mae_ticks.median()),
            "mfe_greater_than_mae_rate": float((group.mfe_ticks > group.mae_ticks).mean()),
            "average_successes_before_first_breach": float(
                group.structure_success_before_first_breach_count.mean()
            ),
            "any_boundary_breach_rate": float((group.boundary_breach_count > 0).mean()),
            "no_relevant_pivot_rate": float(group.no_relevant_pivot.mean()),
            "forced_close_rate": float(group.forced_close_applied.mean()),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def write_diagnostic_summaries(signal_path: Path, output_dir: Path, tick_size: float) -> pd.DataFrame:
    signals = pd.read_csv(signal_path)
    if signals.empty:
        empty = pd.DataFrame()
        for name in ["robust_summary.csv", "monthly_summary.csv", "session_summary.csv",
                     "wick_summary.csv", "body_quartile_summary.csv", "session_block_summary.csv"]:
            empty.to_csv(output_dir / name, index=False)
        return empty

    signals["month"] = signals.session_date.astype(str).str[:7]
    signals["body_ticks"] = (signals.close - signals.open).abs() / tick_size
    robust = robust_group_summary(signals, ["timeframe_minutes", "direction"])
    monthly = robust_group_summary(signals, ["month", "timeframe_minutes", "direction"])
    sessions = robust_group_summary(signals, ["session_date", "timeframe_minutes", "direction"])
    wick = robust_group_summary(signals, ["timeframe_minutes", "direction", "wick_ticks"])

    quartile_pieces: list[pd.DataFrame] = []
    for (timeframe, direction), group in signals.groupby(["timeframe_minutes", "direction"]):
        group = group.copy()
        ranks = group.body_ticks.rank(method="first")
        group["body_quartile"] = pd.qcut(ranks, 4, labels=["Q1", "Q2", "Q3", "Q4"])
        piece = robust_group_summary(group, ["body_quartile"])
        bounds = group.groupby("body_quartile", observed=True).body_ticks.agg(["min", "max"]).reset_index()
        piece = piece.merge(bounds, on="body_quartile", how="left")
        piece.insert(0, "direction", direction)
        piece.insert(0, "timeframe_minutes", timeframe)
        quartile_pieces.append(piece)
    body = pd.concat(quartile_pieces, ignore_index=True)

    block_rows: list[dict[str, object]] = []
    for (timeframe, direction), group in sessions.groupby(["timeframe_minutes", "direction"]):
        daily_means = group.average_pnl_ticks.astype(float)
        count = len(daily_means)
        standard_error = float(daily_means.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(daily_means.mean())
        block_rows.append({
            "timeframe_minutes": timeframe,
            "direction": direction,
            "session_count": count,
            "positive_session_rate": float((daily_means > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(daily_means.median()),
            "session_mean_standard_error_ticks": standard_error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * standard_error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * standard_error if count > 1 else math.nan,
        })
    block = pd.DataFrame(block_rows)

    robust.to_csv(output_dir / "robust_summary.csv", index=False)
    monthly.to_csv(output_dir / "monthly_summary.csv", index=False)
    sessions.to_csv(output_dir / "session_summary.csv", index=False)
    wick.to_csv(output_dir / "wick_summary.csv", index=False)
    body.to_csv(output_dir / "body_quartile_summary.csv", index=False)
    block.to_csv(output_dir / "session_block_summary.csv", index=False)
    return robust


def write_report(config: RunConfig, summary: pd.DataFrame, report_path: Path, roll_note: str) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if not report_path.exists():
        report_path.write_text(
            "# Wickless candle backtest results\n\n"
            "This file is append-only. Each run records its parameters, code-change notes, and results.\n\n"
            "## Methodology\n\n"
            "- Entry is the wickless candle close; dojis are ignored.\n"
            "- Green wick: `open - low <= wick_ticks × 0.25`.\n"
            "- Red wick: `high - open <= wick_ticks × 0.25`.\n"
            "- Pivot highs/lows are strict extrema versus N bars on both sides; tied extrema are not pivots.\n"
            "- Pivots are descriptive measurements, not exits. MFE, MAE, and horizon-close P&L are also reported.\n"
            "- Costs, slippage, stops, and targets are excluded.\n\n",
            encoding="utf-8",
        )
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    lines = [f"## {config.test_name}", "", f"Run time: `{timestamp}`", "", "### Configuration", ""]
    for key, value in asdict(config).items():
        if key not in {"change_notes"}:
            lines.append(f"- `{key}`: `{value}`")
    lines += ["", "### Changes for this test", ""]
    if config.change_notes:
        lines.extend(f"- {note}" for note in config.change_notes)
    else:
        lines.append("- Parameter-only test; no code or methodology change recorded.")
    lines += ["", "### Contract construction", "", roll_note, "", "### Results", ""]
    if summary.empty:
        lines.append("No eligible signals were found.")
    else:
        lines.append(dataframe_to_markdown(summary))
    lines += ["", "### Output files", "", "- `signals.csv`: one row per wickless signal.",
              "- `pivots.csv`: every pivot associated with every signal.",
              "- `summary.csv` and `robust_summary.csv`: aggregate results by timeframe and direction.",
              "- `monthly_summary.csv`, `session_summary.csv`, and `session_block_summary.csv`: stability diagnostics.",
              "- `wick_summary.csv` and `body_quartile_summary.csv`: signal-strength diagnostics.",
              "- `session_quality.csv`: included/excluded session audit.",
              "- `run_config.json`: machine-readable parameters.", ""]
    with report_path.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def dataframe_to_markdown(frame: pd.DataFrame) -> str:
    """Render a compact Markdown table without pandas' optional tabulate package."""
    columns = [str(column) for column in frame.columns]

    def render(value: object) -> str:
        if pd.isna(value):
            return "NA"
        if isinstance(value, (float, np.floating)):
            return f"{float(value):.4f}"
        return str(value).replace("|", "\\|")

    rows = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for values in frame.itertuples(index=False, name=None):
        rows.append("| " + " | ".join(render(value) for value in values) + " |")
    return "\n".join(rows)


def validate_args(args: argparse.Namespace) -> RunConfig:
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(f"Input file does not exist: {input_path}")
    if date.fromisoformat(args.start) > date.fromisoformat(args.end):
        raise SystemExit("--start must be on or before --end")
    if any(tf not in {1, 2, 5, 15, 60} for tf in args.timeframes):
        raise SystemExit("--timeframes may contain only: 1 2 5 15 60")
    if args.wick_ticks < 0 or args.pivot_bars < 1 or args.horizon_bars < 1:
        raise SystemExit("wick ticks must be nonnegative; pivot and horizon bars must be positive")
    if args.tick_size <= 0 or args.chunk_size < 1:
        raise SystemExit("tick size and chunk size must be positive")
    session_start = parse_hhmm(args.session_start)
    force_close = parse_hhmm(args.force_close)
    session_end = parse_hhmm(args.session_end)
    if not (force_close <= session_end):
        raise SystemExit("--force-close must not be later than --session-end")
    # Force timezone validation early.
    pd.Timestamp("2020-01-01", tz=args.timezone)
    return RunConfig(
        input=str(input_path), output_dir=str(Path(args.output_dir)), start=args.start, end=args.end,
        timeframes=tuple(sorted(set(args.timeframes))), wick_ticks=args.wick_ticks,
        pivot_bars=args.pivot_bars, horizon_bars=args.horizon_bars, tick_size=args.tick_size,
        timezone=args.timezone, session_start=session_start.strftime("%H:%M"),
        force_close=force_close.strftime("%H:%M"), session_end=session_end.strftime("%H:%M"),
        chunk_size=args.chunk_size, test_name=args.test_name,
        change_notes=tuple(args.change_note or ()), overwrite=bool(args.overwrite),
        include_incomplete_sessions=bool(args.include_incomplete_sessions),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Databento OHLCV-1m CSV")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--start", required=True, help="First CME session date, YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="Last CME session date, YYYY-MM-DD")
    parser.add_argument("--timeframes", nargs="+", type=int, default=[1, 2, 5, 15, 60])
    parser.add_argument("--wick-ticks", required=True, type=float)
    parser.add_argument("--pivot-bars", required=True, type=int, help="Bars on each side of a pivot")
    parser.add_argument("--horizon-bars", required=True, type=int)
    parser.add_argument("--tick-size", type=float, default=0.25)
    parser.add_argument("--timezone", default="America/Chicago")
    parser.add_argument("--session-start", default="17:00")
    parser.add_argument("--force-close", default="15:45")
    parser.add_argument("--session-end", default="16:00")
    parser.add_argument("--chunk-size", type=int, default=500_000)
    parser.add_argument("--test-name", required=True)
    parser.add_argument("--change-note", action="append", help="Repeat for multiple test-change notes")
    parser.add_argument("--overwrite", action="store_true", help="Replace files in an existing result directory")
    parser.add_argument(
        "--include-incomplete-sessions", action="store_true",
        help="Include the final source session even when data ends before the configured session end",
    )
    return parser


def run(config: RunConfig) -> None:
    input_path = Path(config.input)
    output_dir = Path(config.output_dir)
    result_names = {
        "signals.csv", "pivots.csv", "summary.csv", "robust_summary.csv",
        "roll_schedule.csv", "run_config.json", "session_quality.csv",
    }
    existing_results = [path for path in output_dir.glob("*") if path.name in result_names]
    if existing_results and not config.overwrite:
        names = ", ".join(sorted(path.name for path in existing_results))
        raise SystemExit(
            f"Result directory already contains output files ({names}). "
            "Choose a new --output-dir or pass --overwrite."
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = output_dir.parent / ".cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    fingerprint = cache_fingerprint(input_path, config.timezone, config.session_start)
    daily_cache = cache_dir / f"daily_volume_{fingerprint}.csv"
    metadata_cache = cache_dir / f"daily_volume_{fingerprint}.json"
    daily = build_daily_volume_cache(
        input_path, daily_cache, metadata_cache, config.timezone,
        parse_hhmm(config.session_start), config.chunk_size,
    )
    schedule = build_roll_schedule(daily)
    schedule.to_csv(output_dir / "roll_schedule.csv", index=False)

    summary = SummaryAccumulator()
    signal_path, pivot_path = output_dir / "signals.csv", output_dir / "pivots.csv"
    session_count = 0
    excluded_session_count = 0
    source_last_session = str(daily.session_date.max())
    session_quality_rows: list[dict[str, object]] = []
    with signal_path.open("w", newline="", encoding="utf-8") as signal_file, \
         pivot_path.open("w", newline="", encoding="utf-8") as pivot_file:
        signal_writer = csv.DictWriter(signal_file, fieldnames=SIGNAL_FIELDS)
        pivot_writer = csv.DictWriter(pivot_file, fieldnames=PIVOT_FIELDS)
        signal_writer.writeheader()
        pivot_writer.writeheader()
        for session_day, minute_bars in iter_active_sessions(
            input_path, schedule, config.start, config.end, config.timezone,
            parse_hhmm(config.session_start), config.chunk_size,
        ):
            latest_local = minute_bars.ts_event.max().tz_convert(config.timezone)
            session_end_ts = clock_timestamp(session_day, parse_hhmm(config.session_end), config.timezone)
            is_complete = session_day < source_last_session or latest_local + pd.Timedelta(minutes=1) >= session_end_ts
            session_quality_rows.append({
                "session_date": session_day,
                "latest_active_contract_bar": latest_local.isoformat(),
                "source_last_session": source_last_session,
                "complete": int(is_complete),
                "included": int(is_complete or config.include_incomplete_sessions),
            })
            if not is_complete and not config.include_incomplete_sessions:
                excluded_session_count += 1
                continue
            session_count += 1
            for timeframe in config.timeframes:
                bars = resample_session(
                    minute_bars, timeframe, config.timezone,
                    parse_hhmm(config.session_start), parse_hhmm(config.session_end),
                )
                signals, pivots = analyze_session_timeframe(bars, timeframe, config)
                for row in signals:
                    signal_writer.writerow(row)
                    summary.add(row)
                pivot_writer.writerows(pivots)
            if session_count % 100 == 0:
                print(f"Processed {session_count} sessions", file=sys.stderr)

    summary_frame = pd.DataFrame(summary.rows())
    summary_frame.to_csv(output_dir / "summary.csv", index=False)
    pd.DataFrame(session_quality_rows).to_csv(output_dir / "session_quality.csv", index=False)
    robust_summary = write_diagnostic_summaries(signal_path, output_dir, config.tick_size)
    (output_dir / "run_config.json").write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
    roll_note = (
        "The series is not back-adjusted. The initial contract is the highest-volume contract in "
        "the first available session. Thereafter, it rolls forward only, effective the next session, "
        "when the next quarterly NQ contract's completed session volume exceeds the current contract's."
    )
    write_report(config, robust_summary, Path("backtest_result.md"), roll_note)
    print(
        f"Processed {session_count} complete sessions; excluded {excluded_session_count} incomplete sessions. "
        f"Results: {output_dir}"
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = validate_args(args)
    run(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
