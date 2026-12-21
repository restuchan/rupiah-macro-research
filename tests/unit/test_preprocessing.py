"""Tests for monthly alignment, transformations, and processed runs."""

import json

import numpy as np
import pandas as pd
import pytest

from rupiah_research.data.preprocessing import (
    PreprocessingError,
    load_monthly_snapshot,
    preprocess_snapshot,
    transform_monthly_data,
)
from rupiah_research.data.storage import DataStorageError, save_snapshot
from rupiah_research.utils.config import load_config


@pytest.fixture
def snapshot(tmp_path):
    dates = pd.date_range("2011-01-01", "2025-12-01", freq="MS")
    series = {
        "usd_idr": ("CCUSMA02IDM618N", 9000.0),
        "federal_funds_rate": ("FEDFUNDS", 0.5),
        "brent_crude_oil": ("DCOILBRENTEU", 90.0),
    }
    datasets = {
        name: pd.DataFrame(
            {
                "date": dates,
                "value": base + np.arange(len(dates)),
                "series_id": series_id,
            }
        )
        for name, (series_id, base) in series.items()
    }
    return save_snapshot(datasets, tmp_path / "raw")


def test_complete_alignment_and_transformations(snapshot):
    config = load_config()
    levels, quality = load_monthly_snapshot(snapshot, config)
    result = transform_monthly_data(levels, config)
    assert len(result) == quality["expected_months"] == 180
    assert result.index.name == "date"
    assert result.index.is_unique and result.index.is_monotonic_increasing
    assert list(result.columns) == [
        "usd_idr",
        "fed_funds_rate",
        "brent_price",
        "usd_idr_return",
        "fed_funds_change",
        "brent_log_change",
    ]
    assert result.iloc[0, 3:].isna().all()
    assert result["usd_idr_return"].iloc[1] == pytest.approx(100 * np.log(9001 / 9000))
    assert result["fed_funds_change"].iloc[1] == 1
    assert result["brent_log_change"].iloc[1] == pytest.approx(100 * np.log(91 / 90))
    assert all(not item["missing_months"] for item in quality["sources"].values())


def test_missing_months_and_values_remain_visible(snapshot):
    path = snapshot / "usd_idr.csv"
    frame = pd.read_csv(path)
    frame = frame.drop(index=2)
    frame.loc[4, "value"] = np.nan
    frame.to_csv(path, index=False)
    manifest_path = snapshot / "metadata.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["datasets"]["usd_idr"]["observations"] = len(frame)
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    levels, quality = load_monthly_snapshot(snapshot, load_config())
    result = transform_monthly_data(levels, load_config())
    assert quality["sources"]["usd_idr"]["missing_months"] == ["2011-03"]
    assert quality["sources"]["usd_idr"]["missing_values"] == 1
    assert quality["sources"]["usd_idr"]["aligned_missing_values"] == 2
    assert pd.isna(result.loc["2011-04-01", "usd_idr_return"])
    assert pd.isna(result.loc["2011-06-01", "usd_idr_return"])


def test_duplicate_month_rejected_after_normalization(snapshot):
    path = snapshot / "usd_idr.csv"
    frame = pd.read_csv(path)
    frame.loc[1, "date"] = "2011-01-15"
    frame.to_csv(path, index=False)
    with pytest.raises(PreprocessingError, match="Duplicate monthly"):
        load_monthly_snapshot(snapshot, load_config())


@pytest.mark.parametrize("value", [0, -1])
def test_nonpositive_log_input_rejected(snapshot, value):
    path = snapshot / "brent_crude_oil.csv"
    frame = pd.read_csv(path)
    frame.loc[0, "value"] = value
    frame.to_csv(path, index=False)
    with pytest.raises(PreprocessingError, match="Nonpositive"):
        load_monthly_snapshot(snapshot, load_config())


@pytest.mark.parametrize(
    "field,value",
    [
        ("unit", "USD per IDR"),
        ("measurement", "end_of_period"),
        ("frequency", "daily"),
        ("series_id", "OTHER"),
    ],
)
def test_incompatible_source_definition_rejected(snapshot, field, value):
    config = load_config()
    config["data_sources"]["data_sources"]["usd_idr"][field] = value
    with pytest.raises(PreprocessingError, match="source definition"):
        load_monthly_snapshot(snapshot, config)


def test_incompatible_aggregation_rejected(snapshot):
    config = load_config()
    config["data_sources"]["data_sources"]["brent_crude_oil"]["aggregation"][
        "method"
    ] = "end"
    with pytest.raises(PreprocessingError, match="monthly average"):
        load_monthly_snapshot(snapshot, config)


def test_conflicting_snapshot_units_rejected(snapshot):
    path = snapshot / "metadata.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["datasets"]["usd_idr"]["unit"] = "USD per IDR"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(PreprocessingError, match="unit mismatch"):
        load_monthly_snapshot(snapshot, load_config())


def test_inconsistent_calendar_rejected(snapshot):
    config = load_config()
    config["data_sources"]["alignment"]["expected_observations"] = 179
    with pytest.raises(PreprocessingError, match="calendar configuration"):
        load_monthly_snapshot(snapshot, config)


def test_filling_policy_rejected(snapshot):
    config = load_config()
    config["data_sources"]["alignment"]["policy"]["forward_fill"] = True
    with pytest.raises(PreprocessingError, match="alignment policy"):
        load_monthly_snapshot(snapshot, config)


def test_wrong_series_id_rejected(snapshot):
    path = snapshot / "usd_idr.csv"
    frame = pd.read_csv(path)
    frame["series_id"] = "OTHER"
    frame.to_csv(path, index=False)
    with pytest.raises(DataStorageError, match="Series ID mismatch"):
        load_monthly_snapshot(snapshot, load_config())


@pytest.mark.parametrize(
    "column,value",
    [
        ("date", "invalid"),
        ("value", "invalid"),
        ("value", "inf"),
    ],
)
def test_invalid_observations_rejected(snapshot, column, value):
    path = snapshot / "usd_idr.csv"
    frame = pd.read_csv(path)
    frame[column] = frame[column].astype(object)
    frame.loc[0, column] = value
    frame.to_csv(path, index=False)
    with pytest.raises(DataStorageError):
        load_monthly_snapshot(snapshot, load_config())


def test_outside_calendar_rejected(snapshot):
    path = snapshot / "usd_idr.csv"
    frame = pd.read_csv(path)
    frame.loc[0, "date"] = "2010-12-01"
    frame.to_csv(path, index=False)
    with pytest.raises(PreprocessingError, match="outside"):
        load_monthly_snapshot(snapshot, load_config())


def test_unique_runs_preserve_snapshot_and_record_provenance(snapshot, tmp_path):
    original = {path.name: path.read_bytes() for path in snapshot.iterdir()}
    root = tmp_path / "processed"
    first = preprocess_snapshot(snapshot, root)
    second = preprocess_snapshot(snapshot, root)
    assert first != second
    assert original == {path.name: path.read_bytes() for path in snapshot.iterdir()}
    quality = json.loads((first / "quality.json").read_text(encoding="utf-8"))
    assert quality["snapshot_id"] == snapshot.name
    assert quality["status"] == "aligned"
    assert quality["derived_missing_values"]["usd_idr_return"] == 1
    assert len(quality["sources"]["usd_idr"]["input_sha256"]) == 64
    assert len(pd.read_csv(first / "monthly_data.csv")) == 180


def test_output_inside_snapshot_rejected(snapshot):
    with pytest.raises(PreprocessingError, match="inside the raw snapshot"):
        preprocess_snapshot(snapshot, snapshot / "processed")
