"""Align retained monthly snapshots and calculate research variables."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd

from rupiah_research.data.snapshot_validation import validate_snapshot
from rupiah_research.utils.config import get_project_root, load_config

# Snapshot names, analytical names, and supported source definitions.
SOURCE_SPECS = {
    "usd_idr": ("usd_idr", "CCUSMA02IDM618N", "IDR per USD", "average_of_daily_rates"),
    "federal_funds_rate": ("fed_funds_rate", "FEDFUNDS", "percent", "monthly_average"),
    "brent_crude_oil": (
        "brent_price",
        "DCOILBRENTEU",
        "USD per barrel",
        "monthly_average",
    ),
}
TRANSFORM_METHODS = {
    "usd_idr": "log_return",
    "fed_funds_rate": "first_difference",
    "brent_price": "log_difference",
}


class PreprocessingError(ValueError):
    """Raised when a snapshot or configuration cannot be aligned safely."""


def _calendar(config: dict) -> pd.DatetimeIndex:
    alignment = config["data_sources"]["alignment"]
    period = config["research"]["research_design"]["period"]
    if (
        alignment["target_frequency"] != "monthly"
        or alignment["target_measurement"] != "monthly_average"
        or alignment["date_column"] != "date"
        or period["frequency"] != "monthly"
    ):
        raise PreprocessingError("Only monthly-average alignment is supported.")
    policy = alignment["policy"]
    if (
        policy["missing_observations"] != "preserve_and_report"
        or policy["duplicate_dates"] != "raise_error"
        or any(
            policy[key] for key in ("interpolation", "forward_fill", "backward_fill")
        )
    ):
        raise PreprocessingError("Unsupported alignment policy.")
    months = pd.date_range(
        alignment["expected_start"], alignment["expected_end"], freq="MS"
    )
    if (
        months.empty
        or months[0] != pd.Timestamp(alignment["expected_start"])
        or months[-1] != pd.Timestamp(alignment["expected_end"])
        or str(months[0].to_period("M")) != period["start"]
        or str(months[-1].to_period("M")) != period["end"]
        or len(months) != alignment["expected_observations"]
        or len(months) != period["expected_observations"]
    ):
        raise PreprocessingError("Inconsistent monthly calendar configuration.")
    return months.rename("date")


def _validate_source_config(config: dict) -> None:
    sources = config["data_sources"]["data_sources"]
    for name, (_, series_id, unit, measurement) in SOURCE_SPECS.items():
        source = sources.get(name, {})
        if (
            source.get("series_id") != series_id
            or source.get("unit") != unit
            or source.get("frequency") != "monthly"
            or source.get("measurement") != measurement
        ):
            raise PreprocessingError(f"Unsupported source definition for {name}.")
        aggregation = source.get("aggregation", {})
        if name == "brent_crude_oil":
            if (
                not aggregation.get("required")
                or aggregation.get("method") != "average"
            ):
                raise PreprocessingError("Brent must be acquired as a monthly average.")
        elif aggregation.get("required"):
            raise PreprocessingError(f"Unexpected aggregation for {name}.")


def load_monthly_snapshot(
    snapshot_dir: str | Path, config: dict
) -> tuple[pd.DataFrame, dict]:
    """Load a validated snapshot onto the configured monthly calendar."""
    snapshot = Path(snapshot_dir)
    months = _calendar(config)
    _validate_source_config(config)
    validation = validate_snapshot(snapshot, allow_missing=True)
    if not validation["snapshot_id"]:
        raise PreprocessingError("Snapshot ID is required for provenance.")
    manifest = json.loads((snapshot / "metadata.json").read_text(encoding="utf-8"))
    aligned = pd.DataFrame(index=months)
    quality = {}
    for name, (column, series_id, unit, measurement) in SOURCE_SPECS.items():
        info = manifest["datasets"][name]
        if validation["datasets"][name]["series_id"] != series_id:
            raise PreprocessingError(f"Unexpected series ID for {name}.")
        for field, expected in (
            ("unit", unit),
            ("measurement", measurement),
            ("frequency", "monthly"),
        ):
            if field in info and info[field] != expected:
                raise PreprocessingError(f"Snapshot {field} mismatch for {name}.")
        path = snapshot / info["filename"]
        frame = pd.read_csv(path)
        dates = (
            pd.to_datetime(frame["date"], errors="raise")
            .dt.to_period("M")
            .dt.to_timestamp()
        )
        if dates.duplicated().any():
            raise PreprocessingError(f"Duplicate monthly observations for {name}.")
        if not dates.isin(months).all():
            raise PreprocessingError(
                f"Observations outside the research period for {name}."
            )
        values = pd.to_numeric(frame["value"], errors="raise")
        if name in ("usd_idr", "brent_crude_oil") and (values.dropna() <= 0).any():
            raise PreprocessingError(f"Nonpositive values cannot be logged for {name}.")
        series = pd.Series(values.to_numpy(), index=dates)
        aligned[column] = series.reindex(months)
        missing_months = months.difference(pd.DatetimeIndex(dates))
        quality[column] = {
            "series_id": series_id,
            "unit": unit,
            "measurement": measurement,
            "aggregation": config["data_sources"]["data_sources"][name]["aggregation"],
            "source_definition_basis": "configured source definition",
            "input_filename": info["filename"],
            "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "input_rows": len(frame),
            "missing_months": [date.strftime("%Y-%m") for date in missing_months],
            "missing_values": int(values.isna().sum()),
            "missing_value_months": [
                date.strftime("%Y-%m") for date in dates[values.isna()]
            ],
            "aligned_missing_values": int(aligned[column].isna().sum()),
        }
    return aligned, {
        "snapshot_id": validation["snapshot_id"],
        "manifest_sha256": hashlib.sha256(
            (snapshot / "metadata.json").read_bytes()
        ).hexdigest(),
        "expected_months": len(months),
        "start_month": months[0].strftime("%Y-%m"),
        "end_month": months[-1].strftime("%Y-%m"),
        "sources": quality,
    }


def transform_monthly_data(levels: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Calculate configured changes without filling gaps in the monthly index."""
    result = levels.copy()
    transformations = config["research"]["transformations"]
    for column, method in TRANSFORM_METHODS.items():
        settings = transformations[column]
        if settings["method"] != method:
            raise PreprocessingError(f"Unsupported transformation for {column}.")
        if method == "first_difference":
            values = result[column].diff()
        else:
            if settings.get("scale") != 100:
                raise PreprocessingError(f"Expected a scale of 100 for {column}.")
            if (result[column].dropna() <= 0).any():
                raise PreprocessingError(
                    f"Nonpositive values cannot be logged for {column}."
                )
            values = np.log(result[column]).diff() * settings["scale"]
        output = settings["output"]
        if (
            output
            != {
                "usd_idr": "usd_idr_return",
                "fed_funds_rate": "fed_funds_change",
                "brent_price": "brent_log_change",
            }[column]
        ):
            raise PreprocessingError(f"Unsupported output name for {column}.")
        result[output] = values
    return result


def preprocess_snapshot(
    snapshot_dir: str | Path, output_root: str | Path | None = None
) -> Path:
    """Write a new processed run with a CSV and provenance metadata."""
    config = load_config()
    levels, quality = load_monthly_snapshot(snapshot_dir, config)
    result = transform_monthly_data(levels, config)
    if output_root is None:
        output_root = (
            get_project_root() / config["project"]["storage"]["processed_data"]
        )
    root = Path(output_root).resolve()
    if root.is_relative_to(Path(snapshot_dir).resolve().parent):
        raise PreprocessingError(
            "Processed output cannot be inside the raw snapshot area."
        )
    root.mkdir(parents=True, exist_ok=True)
    created = datetime.now(UTC)
    run_id = f"run_{created:%Y%m%dT%H%M%S%fZ}_{uuid4().hex}"
    run = root / run_id
    run.mkdir(exist_ok=False)
    dataset = run / "monthly_data.csv"
    result.to_csv(dataset, date_format="%Y-%m-%d")
    quality.update(
        {
            "run_id": run_id,
            "created_at_utc": created.isoformat(),
            "dataset": dataset.name,
            "transformations": config["research"]["transformations"],
            "alignment": config["data_sources"]["alignment"],
            "derived_missing_values": {
                name: int(result[name].isna().sum())
                for name in ("usd_idr_return", "fed_funds_change", "brent_log_change")
            },
            "status": "aligned_with_missing"
            if levels.isna().any().any()
            else "aligned",
        }
    )
    (run / "quality.json").write_text(
        json.dumps(quality, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return run
