import json

import pandas as pd
import pytest

from rupiah_research.data.snapshot_validation import (
    validate_snapshot,
)
from rupiah_research.data.storage import (
    DataStorageError,
    save_snapshot,
)


@pytest.fixture
def sample_snapshot(tmp_path):
    dates = pd.to_datetime(
        [
            "2011-01-01",
            "2011-02-01",
        ]
    )

    datasets = {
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

    return save_snapshot(datasets, tmp_path)


def test_validate_snapshot_success(sample_snapshot):
    result = validate_snapshot(sample_snapshot)

    assert result["status"] == "PASS"
    assert result["datasets"]["usd_idr"]["observations"] == 2


def test_validate_snapshot_rejects_missing_metadata(tmp_path):
    with pytest.raises(
        DataStorageError,
        match="metadata file is missing",
    ):
        validate_snapshot(tmp_path)


def test_validate_snapshot_rejects_missing_dataset(
    sample_snapshot,
):
    (sample_snapshot / "usd_idr.csv").unlink()

    with pytest.raises(
        DataStorageError,
        match="Dataset file is missing",
    ):
        validate_snapshot(sample_snapshot)


def test_validate_snapshot_rejects_observation_mismatch(
    sample_snapshot,
):
    metadata_path = sample_snapshot / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    metadata["datasets"]["usd_idr"]["observations"] = 999

    metadata_path.write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )

    with pytest.raises(
        DataStorageError,
        match="Observation count mismatch",
    ):
        validate_snapshot(sample_snapshot)
