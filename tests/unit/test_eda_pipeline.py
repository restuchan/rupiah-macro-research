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
            "usd_idr_return": [np.nan, 1, 1, 1, 1, 1],
            "fed_funds_change": [np.nan, 0, 0.1, -0.1, 0, -0.1],
            "brent_log_change": [np.nan, 5, -3, 2, 2, 2],
        }
    )
    frame.to_csv(run / "monthly_data.csv", index=False, date_format="%Y-%m-%d")
    quality = {
        "run_id": run.name,
        "snapshot_id": "snapshot_example",
        "dataset": "monthly_data.csv",
        "expected_months": 6,
        "alignment": {"expected_start": "2011-01-01", "expected_end": "2011-06-01"},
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
