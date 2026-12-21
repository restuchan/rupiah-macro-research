"""Integration and validation tests for EDA research runs."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import pytest
import yaml

from rupiah_research.analysis.eda_pipeline import (
    EDAError,
    load_processed_run,
    run_eda,
    validate_eda_config,
)
from rupiah_research.data.preprocessing import SOURCE_SPECS
from rupiah_research.utils.config import get_project_root, load_config


@pytest.fixture
def processed_run(tmp_path):
    run = tmp_path / "processed" / "run_example"
    run.mkdir(parents=True)
    dates = pd.date_range("2011-01-01", periods=6, freq="MS")
    frame = pd.DataFrame(
        {
            "date": dates,
            "usd_idr": [9000, 9100, 9200, 9300, 9400, 9500],
            "fed_funds_rate": [0.2, 0.2, 0.3, 0.2, 0.2, 0.1],
            "brent_price": [90, 95, 92, 94, 96, 98],
        }
    )
    frame["usd_idr_return"] = np.log(frame["usd_idr"]).diff() * 100
    frame["fed_funds_change"] = frame["fed_funds_rate"].diff()
    frame["brent_log_change"] = np.log(frame["brent_price"]).diff() * 100
    frame.to_csv(run / "monthly_data.csv", index=False, date_format="%Y-%m-%d")
    config = load_config()
    alignment = dict(config["data_sources"]["alignment"])
    alignment.update(
        expected_start="2011-01-01", expected_end="2011-06-01", expected_observations=6
    )
    sources = {
        level: {
            "series_id": series,
            "unit": unit,
            "measurement": measurement,
            "aggregation": config["data_sources"]["data_sources"][raw]["aggregation"],
            "input_filename": f"{raw}.csv",
            "input_sha256": "a" * 64,
            "input_rows": 6,
            "missing_months": [],
            "missing_values": 0,
            "aligned_missing_values": 0,
        }
        for raw, (level, series, unit, measurement) in SOURCE_SPECS.items()
    }
    quality = {
        "run_id": run.name,
        "snapshot_id": "snapshot_example",
        "created_at_utc": "2011-06-01T00:00:00+00:00",
        "manifest_sha256": "b" * 64,
        "dataset": "monthly_data.csv",
        "expected_months": 6,
        "start_month": "2011-01",
        "end_month": "2011-06",
        "alignment": alignment,
        "sources": sources,
        "transformations": config["research"]["transformations"],
        "derived_missing_values": dict.fromkeys(
            ("usd_idr_return", "fed_funds_change", "brent_log_change"), 1
        ),
        "status": "aligned",
    }
    (run / "quality.json").write_text(json.dumps(quality), encoding="utf-8")
    return run


def test_complete_runs_are_unique_and_preserve_inputs(processed_run):
    # Keep output paths short on Windows, including in restricted temp directories.
    with TemporaryDirectory(prefix="eda_test_", dir=get_project_root()) as directory:
        _check_complete_runs(processed_run, Path(directory))


def _check_complete_runs(processed_run, tmp_path):
    original = {path.name: path.read_bytes() for path in processed_run.iterdir()}
    first = run_eda(processed_run, tmp_path / "runs")
    second = run_eda(processed_run, tmp_path / "runs")
    assert first != second
    assert original == {
        path.name: path.read_bytes() for path in processed_run.iterdir()
    }
    eda = first / "eda"
    metadata = json.loads((eda / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["processed_run_id"] == processed_run.name
    assert metadata["source_snapshot_id"] == "snapshot_example"
    assert metadata["observations"] == 6
    assert len(metadata["input_sha256"]["monthly_data.csv"]) == 64
    assert metadata["status"] == "complete"
    assert (eda / "report.md").is_file()
    assert yaml.safe_load((eda / "configuration.yaml").read_text(encoding="utf-8"))[
        "research"
    ]["eda"]
    for name in (
        "macroeconomic_levels",
        "monthly_changes",
        "distributions",
        "correlation_heatmap",
    ):
        assert (eda / "figures" / f"{name}.png").stat().st_size > 100
    counts = pd.read_csv(eda / "tables" / "correlation_pair_counts.csv", index_col=0)
    assert counts.loc["usd_idr_return", "fed_funds_change"] == 5
    details = json.loads(
        (eda / "tables" / "missing_data_details.json").read_text(encoding="utf-8")
    )
    assert details["usd_idr_return"]["dates"]["2011-01-01"] == "initial_difference"


@pytest.mark.parametrize(
    "problem", ["missing_column", "duplicate", "unordered", "invalid", "infinite"]
)
def test_invalid_processed_data_rejected(processed_run, problem):
    path = processed_run / "monthly_data.csv"
    frame = pd.read_csv(path)
    if problem == "missing_column":
        frame = frame.drop(columns=["usd_idr"])
    elif problem == "duplicate":
        frame.loc[1, "date"] = frame.loc[0, "date"]
    elif problem == "unordered":
        frame = frame.iloc[::-1]
    elif problem == "invalid":
        frame["usd_idr"] = frame["usd_idr"].astype(object)
        frame.loc[0, "usd_idr"] = "invalid"
    else:
        frame["usd_idr"] = frame["usd_idr"].astype(float)
        frame.loc[0, "usd_idr"] = np.inf
    frame.to_csv(path, index=False)
    with pytest.raises(EDAError):
        load_processed_run(processed_run)


def test_missing_metadata_rejected(processed_run):
    (processed_run / "quality.json").unlink()
    with pytest.raises(EDAError, match="Unable to read"):
        load_processed_run(processed_run)


def test_output_cannot_modify_processed_area(processed_run):
    with pytest.raises(EDAError, match="outside raw and processed"):
        run_eda(processed_run, processed_run / "eda")


def test_invalid_configuration_rejected():
    config = load_config()
    config["research"]["eda"]["correlation_missing_policy"] = "listwise"
    with pytest.raises(EDAError, match="correlation_missing_policy"):
        validate_eda_config(config)


@pytest.mark.parametrize(
    "change", ["usd_idr_return", "fed_funds_change", "brent_log_change"]
)
def test_inconsistent_transformation_rejected(processed_run, change):
    path = processed_run / "monthly_data.csv"
    frame = pd.read_csv(path)
    frame.loc[2, change] += 0.01
    frame.to_csv(path, index=False)
    with pytest.raises(EDAError, match="Inconsistent transformation"):
        load_processed_run(processed_run)


def test_unexpected_missing_change_rejected(processed_run):
    path = processed_run / "monthly_data.csv"
    frame = pd.read_csv(path)
    frame.loc[2, "fed_funds_change"] = np.nan
    frame.to_csv(path, index=False)
    quality_path = processed_run / "quality.json"
    quality = json.loads(quality_path.read_text(encoding="utf-8"))
    quality["derived_missing_values"]["fed_funds_change"] = 2
    quality_path.write_text(json.dumps(quality), encoding="utf-8")
    with pytest.raises(EDAError, match="Unexpected missingness"):
        load_processed_run(processed_run)


@pytest.mark.parametrize("field", ["sources", "transformations", "manifest_sha256"])
def test_incomplete_provenance_rejected(processed_run, field):
    path = processed_run / "quality.json"
    quality = json.loads(path.read_text(encoding="utf-8"))
    del quality[field]
    path.write_text(json.dumps(quality), encoding="utf-8")
    with pytest.raises(EDAError):
        load_processed_run(processed_run)
