#!/usr/bin/env python3
"""Analyze the interaction of signal body/ATR geometry and relative volume."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from atr_trailing_analysis import summarize_trades
from wickless_backtest import dataframe_to_markdown


@dataclass(frozen=True)
class InteractionConfig:
    input_trades: str
    output_dir: str
    analysis_start: str
    development_end: str
    analysis_end: str
    ratio_quantiles: tuple[float, ...]
    rvol_boundaries: tuple[float, ...]
    minimum_development_observations: int
    minimum_holdout_observations: int
    test_name: str
    overwrite: bool


def assign_locked_bins(
    trades: pd.DataFrame,
    development_end: str,
    ratio_quantiles: tuple[float, ...],
    rvol_boundaries: tuple[float, ...],
) -> tuple[pd.DataFrame, list[float]]:
    if not ratio_quantiles or tuple(sorted(set(ratio_quantiles))) != ratio_quantiles:
        raise ValueError("Ratio quantiles must be unique and increasing")
    if any(q <= 0 or q >= 1 for q in ratio_quantiles):
        raise ValueError("Ratio quantiles must be strictly between zero and one")
    if not rvol_boundaries or tuple(sorted(set(rvol_boundaries))) != rvol_boundaries:
        raise ValueError("RVOL boundaries must be unique and increasing")
    result = trades.copy()
    result["body_atr_ratio"] = result.body_ticks.astype(float) / result.atr_ticks.astype(float)
    development = result[result.session_date.astype(str) <= development_end].body_atr_ratio
    if development.empty:
        raise ValueError("No development observations")
    ratio_boundaries = [float(value) for value in development.quantile(list(ratio_quantiles), interpolation="linear")]
    if len(set(ratio_boundaries)) != len(ratio_boundaries):
        raise ValueError("Body/ATR ratio boundaries are not unique")
    ratio_edges = [-math.inf, *ratio_boundaries, math.inf]
    rvol_edges = [-math.inf, *rvol_boundaries, math.inf]
    body_labels = [f"B{index + 1}" for index in range(len(ratio_edges) - 1)]
    rvol_labels = [f"R{index + 1}" for index in range(len(rvol_edges) - 1)]
    result["body_atr_bin"] = pd.cut(
        result.body_atr_ratio, ratio_edges, labels=body_labels, include_lowest=True, right=True
    )
    result["rvol_bin_locked"] = pd.cut(
        result.relative_volume, rvol_edges, labels=rvol_labels, include_lowest=True, right=True
    )
    result["interaction_cell"] = (
        result.body_atr_bin.astype(str) + "_" + result.rvol_bin_locked.astype(str)
    )
    return result, ratio_boundaries


def _with_combined_direction(trades: pd.DataFrame) -> pd.DataFrame:
    combined = trades.copy()
    combined["direction"] = "all"
    return pd.concat([trades, combined], ignore_index=True)


def cluster_summary(session_summary: pd.DataFrame, bin_column: str) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    groups = ["analysis_period", "direction", bin_column]
    for keys, group in session_summary.groupby(groups, observed=True, sort=True):
        values = group.average_pnl_ticks.astype(float)
        count = len(values)
        error = float(values.std(ddof=1) / math.sqrt(count)) if count > 1 else math.nan
        mean = float(values.mean())
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], bin_column: keys[2],
            "session_count": count,
            "positive_session_rate": float((values > 0).mean()),
            "average_session_mean_pnl_ticks": mean,
            "median_session_mean_pnl_ticks": float(values.median()),
            "session_mean_standard_error_ticks": error,
            "normal_95pct_ci_low_ticks": mean - 1.96 * error if count > 1 else math.nan,
            "normal_95pct_ci_high_ticks": mean + 1.96 * error if count > 1 else math.nan,
        })
    return pd.DataFrame(rows)


def continuous_interaction_regression(trades: pd.DataFrame) -> pd.DataFrame:
    """OLS diagnostic: P&L ~ log(RVOL) + body/ATR + their interaction."""
    rows: list[dict[str, object]] = []
    for keys, group in trades.groupby(["analysis_period", "direction"], sort=True):
        log_rvol = np.log(group.relative_volume.to_numpy(dtype=float))
        ratio = group.body_atr_ratio.to_numpy(dtype=float)
        interaction = log_rvol * ratio
        matrix = np.column_stack([np.ones(len(group)), log_rvol, ratio, interaction])
        target = group.pnl_atr_units.to_numpy(dtype=float)
        coefficients, _, _, _ = np.linalg.lstsq(matrix, target, rcond=None)
        fitted = matrix @ coefficients
        residual = target - fitted
        total = float(np.sum((target - target.mean()) ** 2))
        r_squared = 1.0 - float(np.sum(residual ** 2)) / total if total > 0 else math.nan
        rows.append({
            "analysis_period": keys[0], "direction": keys[1], "observation_count": len(group),
            "intercept": float(coefficients[0]),
            "log_rvol_coefficient": float(coefficients[1]),
            "body_atr_ratio_coefficient": float(coefficients[2]),
            "interaction_coefficient": float(coefficients[3]),
            "r_squared": r_squared,
        })
    return pd.DataFrame(rows)


def repeated_candidate_summary(
    interaction: pd.DataFrame,
    cluster: pd.DataFrame,
    minimum_development: int,
    minimum_holdout: int,
) -> pd.DataFrame:
    signal = interaction[interaction.direction.ne("all")].copy()
    indexed = signal.set_index(["direction", "interaction_cell", "analysis_period"])
    cluster_indexed = cluster[cluster.direction.ne("all")].set_index(
        ["direction", "interaction_cell", "analysis_period"]
    )
    rows: list[dict[str, object]] = []
    periods = ["development_2024_2025", "holdout_2026"]
    for direction, cell in signal[["direction", "interaction_cell"]].drop_duplicates().itertuples(index=False):
        try:
            dev = indexed.loc[(direction, cell, periods[0])]
            hold = indexed.loc[(direction, cell, periods[1])]
            dev_cluster = cluster_indexed.loc[(direction, cell, periods[0])]
            hold_cluster = cluster_indexed.loc[(direction, cell, periods[1])]
        except KeyError:
            continue
        count_ok = int(dev.observation_count) >= minimum_development and int(hold.observation_count) >= minimum_holdout
        distribution_ok = all(
            float(row.average_pnl_ticks) > 0
            and float(row.median_pnl_ticks) >= 0
            and float(row.trimmed_10pct_average_pnl_ticks) > 0
            and float(row.profit_factor) > 1
            for row in (dev, hold)
        )
        session_ci_positive_both = (
            float(dev_cluster.normal_95pct_ci_low_ticks) > 0
            and float(hold_cluster.normal_95pct_ci_low_ticks) > 0
        )
        rows.append({
            "direction": direction, "interaction_cell": cell,
            "development_observations": int(dev.observation_count),
            "holdout_observations": int(hold.observation_count),
            "development_average_ticks": float(dev.average_pnl_ticks),
            "holdout_average_ticks": float(hold.average_pnl_ticks),
            "development_median_ticks": float(dev.median_pnl_ticks),
            "holdout_median_ticks": float(hold.median_pnl_ticks),
            "development_trimmed_ticks": float(dev.trimmed_10pct_average_pnl_ticks),
            "holdout_trimmed_ticks": float(hold.trimmed_10pct_average_pnl_ticks),
            "development_profit_factor": float(dev.profit_factor),
            "holdout_profit_factor": float(hold.profit_factor),
            "development_session_ci_low": float(dev_cluster.normal_95pct_ci_low_ticks),
            "holdout_session_ci_low": float(hold_cluster.normal_95pct_ci_low_ticks),
            "minimum_counts_pass": int(count_ok),
            "positive_distribution_both": int(count_ok and distribution_ok),
            "positive_session_ci_both": int(count_ok and session_ci_positive_both),
        })
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values(
        ["positive_distribution_both", "holdout_average_ticks", "development_average_ticks"],
        ascending=[False, False, False],
    ).reset_index(drop=True)


def grid(summary: pd.DataFrame, period: str, direction: str, metric: str) -> pd.DataFrame:
    selected = summary[(summary.analysis_period == period) & (summary.direction == direction)].copy()
    split = selected.interaction_cell.str.extract(r"B(?P<body_bin>\d+)_R(?P<rvol_bin>\d+)")
    selected["body_bin"] = "B" + split.body_bin
    selected["rvol_bin"] = "R" + split.rvol_bin
    return selected.pivot(index="body_bin", columns="rvol_bin", values=metric).sort_index().sort_index(axis=1)


def append_report(
    config: InteractionConfig,
    ratio_boundaries: list[float],
    ratio_summary: pd.DataFrame,
    candidates: pd.DataFrame,
    regressions: pd.DataFrame,
    output_dir: Path,
) -> None:
    edges = [-math.inf, *ratio_boundaries, math.inf]
    boundary_frame = pd.DataFrame([
        {
            "body_atr_bin": f"B{index + 1}",
            "lower_body_atr_exclusive": edges[index],
            "upper_body_atr_inclusive": edges[index + 1],
        }
        for index in range(len(edges) - 1)
    ])
    ratio_columns = [
        "analysis_period", "direction", "body_atr_bin", "observation_count", "profitable_rate",
        "average_pnl_ticks", "median_pnl_ticks", "trimmed_10pct_average_pnl_ticks", "profit_factor",
    ]
    candidate_columns = [
        "direction", "interaction_cell", "development_observations", "holdout_observations",
        "development_average_ticks", "holdout_average_ticks", "development_median_ticks",
        "holdout_median_ticks", "development_trimmed_ticks", "holdout_trimmed_ticks",
        "development_profit_factor", "holdout_profit_factor", "positive_distribution_both",
        "positive_session_ci_both",
    ]
    lines = [
        "", "## Body-to-ATR ratio and relative-volume interaction", "",
        "### Test definition", "",
        "- Reused the 46,875 independent five-minute wickless body-trailing outcomes.",
        "- Body/ATR is signal body ticks divided by causal five-minute Wilder ATR(14) ticks.",
        "- Body/ATR quintiles are learned only from 2024-2025; the previously locked RVOL20 boundaries are reused unchanged.",
        "- The interaction is a 5x5 body/ATR-by-RVOL grid, evaluated separately for longs and shorts in development and 2026.",
        "", "### Locked body/ATR ranges", "", dataframe_to_markdown(boundary_frame),
        "", "### Body/ATR standalone results", "", dataframe_to_markdown(ratio_summary[ratio_columns]),
        "", "### Repeated-cell diagnostics", "", dataframe_to_markdown(candidates[candidate_columns]),
        "", "### Continuous interaction regressions", "", dataframe_to_markdown(regressions),
        "", "### Output files", "", f"Outputs are under `{output_dir}`.", "",
    ]
    with Path("backtest_result.md").open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def run(config: InteractionConfig) -> None:
    input_path = Path(config.input_trades)
    output_dir = Path(config.output_dir)
    protected = {"interaction_trades.csv", "interaction_summary.csv", "run_config.json"}
    if any((output_dir / name).exists() for name in protected) and not config.overwrite:
        raise SystemExit("Interaction outputs already exist; choose a new directory or pass --overwrite")
    output_dir.mkdir(parents=True, exist_ok=True)

    trades = pd.read_csv(input_path)
    required = {
        "session_date", "analysis_period", "direction", "body_ticks", "atr_ticks",
        "relative_volume", "pnl_ticks", "pnl_atr_units",
    }
    missing = required - set(trades.columns)
    if missing:
        raise ValueError(f"Input trades missing columns: {sorted(missing)}")
    trades["session_date"] = trades.session_date.astype(str)
    trades = trades[(trades.session_date >= config.analysis_start) & (trades.session_date <= config.analysis_end)].copy()
    trades, ratio_boundaries = assign_locked_bins(
        trades, config.development_end, config.ratio_quantiles, config.rvol_boundaries
    )
    analysis = _with_combined_direction(trades)

    ratio_summary = summarize_trades(analysis, ["analysis_period", "direction", "body_atr_bin"])
    interaction = summarize_trades(analysis, ["analysis_period", "direction", "interaction_cell"])
    monthly = summarize_trades(analysis, ["month", "analysis_period", "direction", "interaction_cell"])
    yearly_source = analysis.copy()
    yearly_source["year"] = yearly_source.session_date.str[:4]
    yearly = summarize_trades(yearly_source, ["year", "direction", "interaction_cell"])
    sessions = summarize_trades(analysis, ["session_date", "analysis_period", "direction", "interaction_cell"])
    cluster = cluster_summary(sessions, "interaction_cell")
    regressions = continuous_interaction_regression(trades)
    candidates = repeated_candidate_summary(
        interaction, cluster,
        config.minimum_development_observations,
        config.minimum_holdout_observations,
    )

    trades.to_csv(output_dir / "interaction_trades.csv", index=False)
    ratio_summary.to_csv(output_dir / "body_atr_ratio_summary.csv", index=False)
    interaction.to_csv(output_dir / "interaction_summary.csv", index=False)
    monthly.to_csv(output_dir / "interaction_monthly_summary.csv", index=False)
    yearly.to_csv(output_dir / "interaction_yearly_summary.csv", index=False)
    sessions.to_csv(output_dir / "interaction_session_summary.csv", index=False)
    cluster.to_csv(output_dir / "interaction_session_cluster_summary.csv", index=False)
    regressions.to_csv(output_dir / "interaction_regression_summary.csv", index=False)
    candidates.to_csv(output_dir / "repeated_candidate_summary.csv", index=False)
    for period in ["development_2024_2025", "holdout_2026"]:
        for direction in ["long", "short"]:
            for metric in [
                "observation_count", "average_pnl_ticks", "median_pnl_ticks",
                "trimmed_10pct_average_pnl_ticks", "profit_factor",
            ]:
                grid(interaction, period, direction, metric).to_csv(
                    output_dir / f"grid_{period}_{direction}_{metric}.csv"
                )

    boundary_payload = {
        "source_period": [config.analysis_start, config.development_end],
        "ratio_quantiles": list(config.ratio_quantiles),
        "body_atr_ratio_boundaries": ratio_boundaries,
        "locked_rvol_boundaries": list(config.rvol_boundaries),
    }
    (output_dir / "interaction_boundaries.json").write_text(json.dumps(boundary_payload, indent=2), encoding="utf-8")
    run_payload = asdict(config) | {"locked_body_atr_ratio_boundaries": ratio_boundaries}
    (output_dir / "run_config.json").write_text(json.dumps(run_payload, indent=2), encoding="utf-8")
    append_report(config, ratio_boundaries, ratio_summary, candidates, regressions, output_dir)
    print(f"Completed interaction analysis for {len(trades)} trades. Results: {output_dir}")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--input-trades", required=True)
    result.add_argument("--output-dir", required=True)
    result.add_argument("--analysis-start", default="2024-01-01")
    result.add_argument("--development-end", default="2025-12-31")
    result.add_argument("--analysis-end", default="2026-07-30")
    result.add_argument("--ratio-quantiles", type=float, nargs="+", default=(0.2, 0.4, 0.6, 0.8))
    result.add_argument("--rvol-boundaries", type=float, nargs="+", required=True)
    result.add_argument("--minimum-development-observations", type=int, default=300)
    result.add_argument("--minimum-holdout-observations", type=int, default=60)
    result.add_argument("--test-name", default="Body/ATR quintiles x time-of-day RVOL quintiles")
    result.add_argument("--overwrite", action="store_true")
    return result


def parse_config(args: argparse.Namespace) -> InteractionConfig:
    return InteractionConfig(
        input_trades=args.input_trades, output_dir=args.output_dir,
        analysis_start=args.analysis_start, development_end=args.development_end,
        analysis_end=args.analysis_end, ratio_quantiles=tuple(args.ratio_quantiles),
        rvol_boundaries=tuple(args.rvol_boundaries),
        minimum_development_observations=args.minimum_development_observations,
        minimum_holdout_observations=args.minimum_holdout_observations,
        test_name=args.test_name, overwrite=args.overwrite,
    )


def main(argv: Sequence[str] | None = None) -> int:
    run(parse_config(parser().parse_args(argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
