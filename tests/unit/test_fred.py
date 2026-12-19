import json

import pandas as pd
import pytest

from rupiah_research.data.acquisition import DataAcquisitionError
from rupiah_research.data.fred import fetch_fred_series


def test_fetch_fred_series_success(monkeypatch):
    mock_response = {
        "observations": [
            {"date": "2011-01-01", "value": "0.17"},
            {"date": "2011-02-01", "value": "0.16"},
        ]
    }

    def mock_fetch_url(url, params=None, timeout=30):
        assert params["series_id"] == "FEDFUNDS"
        assert "frequency" not in params
        assert "aggregation_method" not in params
        return json.dumps(mock_response)

    monkeypatch.setattr(
        "rupiah_research.data.fred.fetch_url",
        mock_fetch_url,
    )

    result = fetch_fred_series(
        series_id="FEDFUNDS",
        observation_start="2011-01-01",
        observation_end="2011-02-28",
        api_key="test-key",
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result["value"].iloc[0] == 0.17
    assert result["series_id"].iloc[0] == "FEDFUNDS"


def test_fetch_fred_series_brent_uses_monthly_average(
    monkeypatch,
):
    mock_response = {
        "observations": [
            {"date": "2011-01-01", "value": "96.52"},
        ]
    }

    def mock_fetch_url(url, params=None, timeout=30):
        assert params["series_id"] == "DCOILBRENTEU"
        assert params["frequency"] == "m"
        assert params["aggregation_method"] == "avg"
        return json.dumps(mock_response)

    monkeypatch.setattr(
        "rupiah_research.data.fred.fetch_url",
        mock_fetch_url,
    )

    result = fetch_fred_series(
        series_id="DCOILBRENTEU",
        observation_start="2011-01-01",
        observation_end="2011-01-31",
        api_key="test-key",
    )

    assert len(result) == 1
    assert result["series_id"].iloc[0] == "DCOILBRENTEU"


def test_fetch_fred_series_missing_api_key(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)

    with pytest.raises(
        DataAcquisitionError,
        match="FRED_API_KEY",
    ):
        fetch_fred_series(
            series_id="FEDFUNDS",
            observation_start="2011-01-01",
            observation_end="2011-12-31",
        )


def test_fetch_fred_series_invalid_json(monkeypatch):
    def mock_fetch_url(url, params=None, timeout=30):
        return "invalid-json"

    monkeypatch.setattr(
        "rupiah_research.data.fred.fetch_url",
        mock_fetch_url,
    )

    with pytest.raises(
        DataAcquisitionError,
        match="invalid JSON",
    ):
        fetch_fred_series(
            series_id="FEDFUNDS",
            observation_start="2011-01-01",
            observation_end="2011-12-31",
            api_key="test-key",
        )
