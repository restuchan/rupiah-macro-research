"""Validation utilities for stored research snapshots."""

import json
from pathlib import Path

import pandas as pd

from rupiah_research.data.storage import (
    EXPECTED_DATASETS,
    REQUIRED_COLUMNS,
    DataStorageError,
)


def validate_snapshot(snapshot_dir: str | Path, *, allow_missing: bool = False) -> dict:
    """Validate snapshot files and their metadata."""
    snapshot_path = Path(snapshot_dir)
    metadata_path = snapshot_path / "metadata.json"

    if not snapshot_path.is_dir():
        raise DataStorageError("Snapshot directory does not exist.")

    if not metadata_path.is_file():
        raise DataStorageError("Snapshot metadata file is missing.")

    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DataStorageError(f"Unable to read snapshot metadata: {exc}") from exc

    dataset_metadata = metadata.get("datasets")

    if not isinstance(dataset_metadata, dict):
        raise DataStorageError("Invalid dataset metadata structure.")

    if set(dataset_metadata) != EXPECTED_DATASETS:
        raise DataStorageError(
            "Snapshot metadata does not contain all expected datasets."
        )

    results = {}

    for dataset_name in sorted(EXPECTED_DATASETS):
        dataset_info = dataset_metadata[dataset_name]
        filename = dataset_info.get("filename")

        if not isinstance(filename, str):
            raise DataStorageError(f"Invalid filename metadata for {dataset_name}.")

        if Path(filename).name != filename:
            raise DataStorageError(f"Invalid dataset filename for {dataset_name}.")

        csv_path = snapshot_path / filename

        if not csv_path.is_file():
            raise DataStorageError(f"Dataset file is missing: {filename}")

        try:
            dataframe = pd.read_csv(csv_path)
        except (OSError, pd.errors.ParserError) as exc:
            raise DataStorageError(f"Unable to read {filename}: {exc}") from exc

        if not REQUIRED_COLUMNS.issubset(dataframe.columns):
            raise DataStorageError(f"Dataset {dataset_name} has invalid columns.")

        if dataframe.empty:
            raise DataStorageError(f"Dataset {dataset_name} is empty.")

        dataframe["date"] = pd.to_datetime(
            dataframe["date"],
            format="ISO8601",
            errors="coerce",
        )

        try:
            dataframe["value"] = pd.to_numeric(dataframe["value"], errors="raise")
        except (ValueError, TypeError) as exc:
            raise DataStorageError(
                f"Dataset {dataset_name} contains invalid values."
            ) from exc

        if dataframe["date"].isna().any():
            raise DataStorageError(f"Dataset {dataset_name} contains invalid dates.")

        if not allow_missing and dataframe["value"].isna().any():
            raise DataStorageError(f"Dataset {dataset_name} contains missing values.")

        if (
            not dataframe["value"]
            .dropna()
            .map(lambda value: abs(value) != float("inf"))
            .all()
        ):
            raise DataStorageError(f"Dataset {dataset_name} contains infinite values.")

        if dataframe["date"].duplicated().any():
            raise DataStorageError(f"Dataset {dataset_name} contains duplicate dates.")

        if not dataframe["date"].is_monotonic_increasing:
            raise DataStorageError(f"Dataset {dataset_name} dates are not ascending.")

        series_ids = dataframe["series_id"].dropna().unique()

        if dataframe["series_id"].isna().any() or len(series_ids) != 1:
            raise DataStorageError(
                f"Dataset {dataset_name} has inconsistent series IDs."
            )

        if str(series_ids[0]) != str(dataset_info.get("series_id")):
            raise DataStorageError(f"Series ID mismatch for {dataset_name}.")

        if len(dataframe) != dataset_info.get("observations"):
            raise DataStorageError(f"Observation count mismatch for {dataset_name}.")

        results[dataset_name] = {
            "observations": len(dataframe),
            "series_id": str(series_ids[0]),
            "start_date": str(dataframe["date"].min().date()),
            "end_date": str(dataframe["date"].max().date()),
        }

    return {
        "snapshot_id": metadata.get("snapshot_id"),
        "datasets": results,
        "status": "PASS",
    }
