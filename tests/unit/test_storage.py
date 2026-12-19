import json

import pandas as pd
import pytest

from rupiah_research.data.storage import (
    DataStorageError,
    save_snapshot,
)


@pytest.fixture
def sample_datasets():
    dates = pd.to_datetime(["2011-01-01", "2011-02-01"])

    return {
        "usd_idr": pd.DataFrame(
            {
                "date": dates,
                "value": [9030.52, 8913.55],
                "series_id": ["CCUSMA02IDM618N"] * 2,
            }
        ),
        "federal_funds_rate": pd.DataFrame(
            {
                "date": dates,
                "value": [0.17, 0.16],
                "series_id": ["FEDFUNDS"] * 2,
            }
        ),
        "brent_crude_oil": pd.DataFrame(
            {
                "date": dates,
                "value": [96.52, 103.72],
                "series_id": ["DCOILBRENTEU"] * 2,
            }
        ),
    }


def test_save_snapshot_creates_expected_files(
    tmp_path,
    sample_datasets,
):
    snapshot_dir = save_snapshot(
        datasets=sample_datasets,
        snapshot_root=tmp_path,
    )

    assert snapshot_dir.exists()
    assert (snapshot_dir / "usd_idr.csv").exists()
    assert (snapshot_dir / "federal_funds_rate.csv").exists()
    assert (snapshot_dir / "brent_crude_oil.csv").exists()
    assert (snapshot_dir / "metadata.json").exists()


def test_save_snapshot_metadata(
    tmp_path,
    sample_datasets,
):
    snapshot_dir = save_snapshot(
        datasets=sample_datasets,
        snapshot_root=tmp_path,
        metadata={"provider": "FRED"},
    )

    metadata = json.loads((snapshot_dir / "metadata.json").read_text(encoding="utf-8"))

    assert metadata["storage_format"] == "csv"
    assert metadata["metadata"]["provider"] == "FRED"
    assert metadata["datasets"]["usd_idr"]["observations"] == 2


def test_save_snapshot_preserves_previous_snapshots(
    tmp_path,
    sample_datasets,
):
    first = save_snapshot(sample_datasets, tmp_path)
    second = save_snapshot(sample_datasets, tmp_path)

    assert first.exists()
    assert second.exists()
    assert first != second


def test_save_snapshot_rejects_missing_dataset(
    tmp_path,
    sample_datasets,
):
    sample_datasets.pop("usd_idr")

    with pytest.raises(DataStorageError):
        save_snapshot(sample_datasets, tmp_path)


def test_save_snapshot_rejects_duplicate_dates(
    tmp_path,
    sample_datasets,
):
    sample_datasets["usd_idr"] = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2011-01-01",
                    "2011-01-01",
                ]
            ),
            "value": [9030.52, 9031.00],
            "series_id": [
                "CCUSMA02IDM618N",
                "CCUSMA02IDM618N",
            ],
        }
    )

    with pytest.raises(
        DataStorageError,
        match="duplicate dates",
    ):
        save_snapshot(sample_datasets, tmp_path)
