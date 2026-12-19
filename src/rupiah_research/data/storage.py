"""Utilities for storing historical research dataset snapshots."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = {"date", "value", "series_id"}

EXPECTED_DATASETS = {
    "usd_idr",
    "federal_funds_rate",
    "brent_crude_oil",
}


class DataStorageError(Exception):
    """Raised when dataset snapshot storage fails."""


def validate_datasets(
    datasets: dict[str, pd.DataFrame],
) -> None:
    """Validate datasets before storing a snapshot."""
    if set(datasets) != EXPECTED_DATASETS:
        raise DataStorageError(
            "Dataset keys must match the expected research variables."
        )

    for name, dataframe in datasets.items():
        if not isinstance(dataframe, pd.DataFrame):
            raise DataStorageError(f"Dataset '{name}' must be a pandas DataFrame.")

        if not REQUIRED_COLUMNS.issubset(dataframe.columns):
            raise DataStorageError(f"Dataset '{name}' is missing required columns.")

        if dataframe.empty:
            raise DataStorageError(f"Dataset '{name}' cannot be empty.")

        if dataframe["date"].isna().any():
            raise DataStorageError(f"Dataset '{name}' contains invalid dates.")

        if dataframe["date"].duplicated().any():
            raise DataStorageError(f"Dataset '{name}' contains duplicate dates.")


def save_snapshot(
    datasets: dict[str, pd.DataFrame],
    snapshot_root: str | Path,
    metadata: dict[str, Any] | None = None,
) -> Path:
    """Save research datasets and metadata in a new snapshot directory."""
    validate_datasets(datasets)

    root = Path(snapshot_root)
    root.mkdir(parents=True, exist_ok=True)

    created_at = datetime.now(UTC)
    snapshot_id = created_at.strftime("%Y%m%dT%H%M%S%fZ")
    snapshot_dir = root / snapshot_id

    try:
        snapshot_dir.mkdir(parents=False, exist_ok=False)

        dataset_metadata = {}

        for name, dataframe in datasets.items():
            filename = f"{name}.csv"
            output_path = snapshot_dir / filename

            dataframe.to_csv(
                output_path,
                index=False,
                date_format="%Y-%m-%d",
            )

            dataset_metadata[name] = {
                "filename": filename,
                "observations": len(dataframe),
                "series_id": str(dataframe["series_id"].iloc[0]),
                "start_date": str(dataframe["date"].min().date()),
                "end_date": str(dataframe["date"].max().date()),
            }

        manifest = {
            "snapshot_id": snapshot_id,
            "created_at_utc": created_at.isoformat(),
            "storage_format": "csv",
            "datasets": dataset_metadata,
            "metadata": metadata or {},
        }

        metadata_path = snapshot_dir / "metadata.json"

        metadata_path.write_text(
            json.dumps(
                manifest,
                indent=4,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    except (OSError, ValueError, TypeError) as exc:
        raise DataStorageError(f"Failed to save dataset snapshot: {exc}") from exc

    return snapshot_dir
