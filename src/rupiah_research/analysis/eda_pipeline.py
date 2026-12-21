"""Run reproducible exploratory analysis on a retained processed dataset."""

import hashlib
import json
import os
import platform
import subprocess
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
import yaml

from rupiah_research.analysis.eda_statistics import (
    CHANGES,
    LEVELS,
    VARIABLES,
    correlation_tables,
    descriptive_statistics,
    distribution_summary,
    missing_data_summary,
)
from rupiah_research.utils.config import get_project_root, load_config
from rupiah_research.visualization.eda import write_eda_figures


class EDAError(ValueError):
    """Raised when an EDA input or configuration is invalid."""


def validate_eda_config(config: dict) -> dict:
    """Validate the supported statistical conventions."""
    settings = config["research"].get("eda", {})
    expected = {
        "level_variables": list(LEVELS),
        "analytical_variables": list(CHANGES),
        "standard_deviation_ddof": 1,
        "quantiles": [0.25, 0.5, 0.75],
        "histogram_bins": "auto",
        "correlation_methods": ["pearson", "spearman"],
        "correlation_missing_policy": "pairwise_complete",
    }
    for key, value in expected.items():
        if settings.get(key) != value:
            raise EDAError(f"Unsupported EDA setting: {key}.")
    if not isinstance(settings.get("iqr_multiplier"), (int, float)) or not (
        np.isfinite(settings["iqr_multiplier"]) and settings["iqr_multiplier"] > 0
    ):
        raise EDAError("The IQR multiplier must be positive and finite.")
    if type(settings.get("figure_dpi")) is not int or settings["figure_dpi"] < 72:
        raise EDAError("Figure DPI must be an integer of at least 72.")
    return settings


def load_processed_run(run_dir: str | Path) -> tuple[pd.DataFrame, dict]:
    """Read and validate the monthly CSV and its Step 18 quality metadata."""
    run = Path(run_dir)
    try:
        quality = json.loads((run / "quality.json").read_text(encoding="utf-8"))
        if (
            not isinstance(quality, dict)
            or not quality.get("run_id")
            or not quality.get("snapshot_id")
        ):
            raise EDAError("Processed run provenance is incomplete.")
        if quality.get("dataset") != "monthly_data.csv":
            raise EDAError("Unexpected processed dataset filename.")
        frame = pd.read_csv(run / "monthly_data.csv")
    except (OSError, json.JSONDecodeError, pd.errors.ParserError) as exc:
        raise EDAError(f"Unable to read processed run: {exc}") from exc
    if not {"date", *VARIABLES}.issubset(frame.columns) or frame.empty:
        raise EDAError("Processed data is empty or missing required columns.")
    dates = pd.to_datetime(frame["date"], format="ISO8601", errors="coerce")
    if (
        dates.isna().any()
        or dates.duplicated().any()
        or not dates.is_monotonic_increasing
    ):
        raise EDAError("Dates must be valid, unique, and ascending.")
    if not dates.dt.is_month_start.all():
        raise EDAError("Dates must use month-start labels.")
    alignment = quality.get("alignment", {})
    try:
        expected = pd.date_range(
            alignment["expected_start"], alignment["expected_end"], freq="MS"
        )
    except (KeyError, ValueError, TypeError) as exc:
        raise EDAError("Processed calendar metadata is invalid.") from exc
    if not pd.DatetimeIndex(dates).equals(expected) or len(frame) != quality.get(
        "expected_months"
    ):
        raise EDAError("Processed data does not match its monthly calendar.")
    frame = frame.set_index(pd.DatetimeIndex(dates, name="date")).loc[
        :, list(VARIABLES)
    ]
    for name in VARIABLES:
        try:
            frame[name] = pd.to_numeric(frame[name], errors="raise")
        except (ValueError, TypeError) as exc:
            raise EDAError(f"Non-numeric observations in {name}.") from exc
        if np.isinf(frame[name].to_numpy(dtype=float)).any():
            raise EDAError(f"Infinite observations in {name}.")
    return frame, quality


def _git_metadata() -> dict:
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=get_project_root(),
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=get_project_root(),
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        return {"commit": commit, "working_tree_dirty": bool(status)}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "working_tree_dirty": None}


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _report(
    descriptive: pd.DataFrame,
    distributions: pd.DataFrame,
    correlations: dict[str, pd.DataFrame],
    counts: pd.DataFrame,
    missing: pd.DataFrame,
    run_id: str,
) -> str:
    lines = [
        "# Exploratory Data Analysis",
        "",
        f"Research run: `{run_id}`",
        "",
        "## Data coverage",
        "",
        f"The aligned calendar contains {int(missing.iloc[0]['expected'])} "
        "monthly observations.",
        "Missing values are preserved. See the missing-data tables for causes.",
        f"Level gaps total {int(missing['level_gap'].sum())} across variables.",
        f"Initial differences account for {int(missing['initial_difference'].sum())} "
        "missing values.",
        f"Propagated gaps total {int(missing['propagated_gap'].sum())}.",
        f"Unexpected missing changes total {int(missing['unexpected_missing'].sum())}.",
        "",
        "## Descriptive statistics",
        "",
        "| Variable | Count | Mean | Standard deviation |",
        "|---|---:|---:|---:|",
    ]
    for name, row in descriptive.iterrows():
        lines.append(
            f"| {name} | {int(row['count'])} | {row['mean']:.4g} | {row['std']:.4g} |"
        )
    lines += [
        "",
        "## Distributions",
        "",
        "| Variable | Potential IQR outliers |",
        "|---|---:|",
    ]
    for name, row in distributions.iterrows():
        lines.append(f"| {name} | {int(row['potential_outliers'])} |")
    lines += ["", "## Contemporaneous associations", ""]
    for name in CHANGES[1:]:
        values = [matrix.loc[CHANGES[0], name] for matrix in correlations.values()]
        pearson, spearman = [
            f"{value:.3f}" if pd.notna(value) else "undefined" for value in values
        ]
        lines.append(
            f"- `{CHANGES[0]}` and `{name}` have Pearson correlation "
            f"{pearson} and Spearman correlation {spearman} "
            f"(`n = {int(counts.loc[CHANGES[0], name])}`)."
        )
    lines += [
        "",
        "## Interpretation and limitations",
        "",
        "These correlations describe contemporaneous associations. Serial dependence, "
        "extreme observations and changing economic conditions can influence them.",
        "A positive USD/IDR return indicates rupiah depreciation.",
        "Federal Funds Rate changes do not isolate unexpected policy shocks.",
        "The association between the two explanatory changes is in the "
        "correlation tables. Joint significance requires later modeling.",
        "The monthly change plots show variation over time. Rolling volatility "
        "is reserved for the dedicated volatility analysis.",
        "IQR flags identify observations for review. All observations are retained.",
        "Stationarity, lag selection, joint significance and causal identification "
        "are outside this descriptive analysis.",
        "",
        "See the tables and figures for distributions, sample sizes and time patterns.",
        "",
    ]
    return "\n".join(lines)


def run_eda(processed_run: str | Path, output_root: str | Path | None = None) -> Path:
    """Generate a new EDA research run without changing its inputs."""
    config = load_config()
    settings = validate_eda_config(config)
    source = Path(processed_run).resolve()
    data, quality = load_processed_run(source)
    root = (
        Path(output_root)
        if output_root is not None
        else (get_project_root() / config["project"]["storage"]["research_runs"])
    )
    root = root.resolve()
    protected = [
        source.parent,
        get_project_root() / config["project"]["storage"]["raw_data"],
        get_project_root() / config["project"]["storage"]["processed_data"],
    ]
    if any(root.is_relative_to(path.resolve()) for path in protected):
        raise EDAError("Research outputs must be outside raw and processed data.")
    descriptive = descriptive_statistics(data)
    distributions = distribution_summary(data, settings["iqr_multiplier"])
    correlations, counts = correlation_tables(data)
    missing, details = missing_data_summary(data)
    created = datetime.now(UTC)
    run_id = f"run_{created:%Y%m%dT%H%M%S%fZ}_{uuid4().hex}"
    root.mkdir(parents=True, exist_ok=True)
    run = root / run_id
    run.mkdir(exist_ok=False)
    eda = run / "eda"
    tables = eda / "tables"
    tables.mkdir(parents=True)
    descriptive.to_csv(tables / "descriptive_statistics.csv")
    distributions.to_csv(tables / "distribution_summary.csv")
    missing.to_csv(tables / "missing_data_summary.csv")
    for method, matrix in correlations.items():
        matrix.to_csv(tables / f"correlation_{method}.csv")
    counts.to_csv(tables / "correlation_pair_counts.csv")
    (tables / "missing_data_details.json").write_text(
        json.dumps(details, indent=2) + "\n", encoding="utf-8"
    )
    write_eda_figures(
        data, correlations["pearson"], eda / "figures", settings["figure_dpi"]
    )
    (eda / "configuration.yaml").write_text(
        yaml.safe_dump(config, sort_keys=False), encoding="utf-8"
    )
    (eda / "report.md").write_text(
        _report(descriptive, distributions, correlations, counts, missing, run_id),
        encoding="utf-8",
    )
    metadata = {
        "run_id": run_id,
        "created_at_utc": created.isoformat(),
        "processed_run_id": quality["run_id"],
        "source_snapshot_id": quality["snapshot_id"],
        "input_sha256": {
            name: _hash(source / name) for name in ("monthly_data.csv", "quality.json")
        },
        "input_quality": quality,
        "git": _git_metadata(),
        "python": platform.python_version(),
        "packages": {
            name: version(name)
            for name in ("numpy", "pandas", "scipy", "matplotlib", "PyYAML")
        },
        "observations": len(data),
        "valid_observations": {
            name: int(data[name].notna().sum()) for name in VARIABLES
        },
        "settings": settings,
        "status": "complete",
        "outputs": sorted(
            str(path.relative_to(eda)).replace("\\", "/")
            for path in eda.rglob("*")
            if path.is_file()
        )
        + ["metadata.json"],
    }
    (eda / "metadata.json").write_text(
        json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return run
