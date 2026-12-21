"""Run reproducible exploratory analysis on a retained processed dataset."""

import hashlib
import json
import os
import platform
import re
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
    SPEARMAN_DECIMAL_PLACES,
    VARIABLES,
    correlation_tables,
    descriptive_statistics,
    distribution_summary,
    missing_data_summary,
)
from rupiah_research.data.preprocessing import SOURCE_SPECS, TRANSFORM_METHODS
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
        "spearman_decimal_places": SPEARMAN_DECIMAL_PLACES,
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
    tolerances = settings.get("transformation_tolerances", {})
    if not isinstance(tolerances, dict) or set(tolerances) != set(CHANGES):
        raise EDAError("Transformation tolerances are incomplete.")
    for name, tolerance in tolerances.items():
        if not isinstance(tolerance, dict) or set(tolerance) != {"atol", "rtol"}:
            raise EDAError(f"Invalid transformation tolerance for {name}.")
        if any(
            type(value) not in (int, float) or not np.isfinite(value) or value < 0
            for value in tolerance.values()
        ):
            raise EDAError(f"Invalid transformation tolerance for {name}.")
    return settings


def _valid_hash(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _validate_quality(quality: dict, frame: pd.DataFrame, config: dict) -> None:
    """Check essential Step 18 provenance and its consistency with the CSV."""
    if not all(
        isinstance(quality.get(key), str) and quality[key].strip()
        for key in ("run_id", "snapshot_id", "created_at_utc")
    ):
        raise EDAError("Processed run identifiers or timestamp are invalid.")
    try:
        timestamp = datetime.fromisoformat(quality["created_at_utc"])
    except ValueError as exc:
        raise EDAError("Processed creation timestamp is invalid.") from exc
    if timestamp.utcoffset() != UTC.utcoffset(timestamp):
        raise EDAError("Processed creation timestamp must be UTC.")
    alignment = quality["alignment"]
    if (
        alignment.get("target_frequency") != "monthly"
        or alignment.get("target_measurement") != "monthly_average"
        or alignment.get("date_column") != "date"
        or alignment.get("expected_observations") != len(frame)
        or alignment.get("policy") != config["data_sources"]["alignment"]["policy"]
    ):
        raise EDAError("Processed alignment definition is invalid.")
    if not _valid_hash(quality.get("manifest_sha256")):
        raise EDAError("Processed manifest hash is missing or invalid.")
    if quality.get("transformations") != config["research"]["transformations"]:
        raise EDAError(
            "Processed transformation definitions are missing or incompatible."
        )
    transformations = quality["transformations"]
    for level, change in zip(LEVELS, CHANGES, strict=True):
        expected = {"method": TRANSFORM_METHODS[level], "output": change}
        if level != "fed_funds_rate":
            expected["scale"] = 100
        if transformations.get(level) != expected:
            raise EDAError(f"Unsupported transformation definition for {level}.")
    sources = quality.get("sources")
    if not isinstance(sources, dict) or set(sources) != set(LEVELS):
        raise EDAError("Processed source definitions are incomplete.")
    for raw_name, (level, series_id, unit, measurement) in SOURCE_SPECS.items():
        source = sources[level]
        if (
            not isinstance(source, dict)
            or any(
                source.get(key) != value
                for key, value in (
                    ("series_id", series_id),
                    ("unit", unit),
                    ("measurement", measurement),
                    ("input_filename", f"{raw_name}.csv"),
                )
            )
            or not _valid_hash(source.get("input_sha256"))
        ):
            raise EDAError(f"Invalid source provenance for {level}.")
        if not isinstance(source.get("missing_months"), list):
            raise EDAError(f"Missing source coverage for {level}.")
        missing_months = source["missing_months"]
        missing_labels = set(frame.index[frame[level].isna()].strftime("%Y-%m"))
        if (
            any(not isinstance(month, str) for month in missing_months)
            or len(set(missing_months)) != len(missing_months)
            or any(month not in missing_labels for month in missing_months)
        ):
            raise EDAError(f"Invalid missing-month metadata for {level}.")
        missing = int(frame[level].isna().sum())
        if source.get("aligned_missing_values") != missing:
            raise EDAError(f"Source missing count mismatch for {level}.")
        if source.get("input_rows") != len(frame) - len(source["missing_months"]):
            raise EDAError(f"Source row count mismatch for {level}.")
        if source.get("missing_values") != missing - len(source["missing_months"]):
            raise EDAError(f"Source value count mismatch for {level}.")
        aggregation = source.get("aggregation")
        expected_aggregation = (
            {"required": True, "method": "average"}
            if level == "brent_price"
            else {"required": False, "method": None}
        )
        if aggregation != expected_aggregation:
            raise EDAError(f"Invalid aggregation provenance for {level}.")
    if quality.get("derived_missing_values") != {
        name: int(frame[name].isna().sum()) for name in CHANGES
    }:
        raise EDAError("Processed derived missing counts do not match the dataset.")
    if quality.get("start_month") != frame.index[0].strftime("%Y-%m") or quality.get(
        "end_month"
    ) != frame.index[-1].strftime("%Y-%m"):
        raise EDAError("Processed month coverage metadata does not match the dataset.")
    expected_status = (
        "aligned_with_missing" if frame[list(LEVELS)].isna().any().any() else "aligned"
    )
    if quality.get("status") != expected_status:
        raise EDAError("Processed alignment status is inconsistent.")


def _validate_transformations(data: pd.DataFrame, tolerances: dict) -> None:
    """Verify Step 18 changes without altering or filling the input."""
    for level, change in zip(LEVELS, CHANGES, strict=True):
        values = data[level]
        if level != "fed_funds_rate":
            if (values.dropna() <= 0).any():
                raise EDAError(f"Nonpositive logarithm input for {level}.")
            expected = np.log(values).diff() * 100
        else:
            expected = values.diff()
        actual = data[change]
        if not actual.isna().equals(expected.isna()):
            raise EDAError(f"Unexpected missingness in {change}.")
        tolerance = tolerances[change]
        if not np.allclose(actual, expected, equal_nan=True, **tolerance):
            raise EDAError(f"Inconsistent transformation for {change}.")


def load_processed_run(
    run_dir: str | Path, config: dict | None = None
) -> tuple[pd.DataFrame, dict]:
    """Read and validate the monthly CSV and its Step 18 quality metadata."""
    run = Path(run_dir)
    config = load_config() if config is None else config
    settings = validate_eda_config(config)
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
    rate = frame["fed_funds_rate"].dropna()
    if ((rate - rate.round(2)).abs() > 1e-10).any():
        raise EDAError("Federal Funds levels exceed the supported source precision.")
    _validate_quality(quality, frame, config)
    _validate_transformations(frame, settings["transformation_tolerances"])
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
    data, quality = load_processed_run(source, config)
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
    correlations, counts = correlation_tables(data, settings["spearman_decimal_places"])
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
