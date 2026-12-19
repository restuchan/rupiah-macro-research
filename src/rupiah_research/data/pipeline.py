"""Orchestration utilities for FRED dataset acquisition and storage."""

from pathlib import Path

import pandas as pd

from rupiah_research.data.fred import (
    FRED_SERIES,
    fetch_fred_series,
)
from rupiah_research.data.storage import save_snapshot
from rupiah_research.utils.config import (
    get_project_root,
    load_config,
)


def acquire_and_store_fred_snapshot(
    snapshot_root: str | Path | None = None,
    api_key: str | None = None,
) -> Path:
    """Acquire all configured FRED datasets and store a snapshot."""
    config = load_config()

    source_catalog = config["data_sources"]["data_sources"]

    datasets: dict[str, pd.DataFrame] = {}

    for variable_name, series_id in FRED_SERIES.items():
        source = source_catalog.get(variable_name)

        if source is None:
            raise ValueError(f"Missing data source configuration: {variable_name}")

        if source["series_id"] != series_id:
            raise ValueError(f"Series ID mismatch for {variable_name}.")

        datasets[variable_name] = fetch_fred_series(
            series_id=series_id,
            observation_start=source["observation_start"],
            observation_end=source["observation_end"],
            api_key=api_key,
        )

    if snapshot_root is None:
        snapshot_root = get_project_root() / "data" / "raw" / "fred" / "snapshots"

    metadata = {
        "provider": "Federal Reserve Economic Data (FRED)",
        "research_period": {
            "start": "2011-01-01",
            "end": "2025-12-31",
        },
        "frequency": "monthly",
        "variables": list(datasets.keys()),
    }

    return save_snapshot(
        datasets=datasets,
        snapshot_root=snapshot_root,
        metadata=metadata,
    )
