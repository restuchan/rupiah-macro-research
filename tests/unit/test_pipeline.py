import pandas as pd

from rupiah_research.data.pipeline import (
    acquire_and_store_fred_snapshot,
)


def test_acquire_and_store_fred_snapshot(
    monkeypatch,
    tmp_path,
):
    sample_data = pd.DataFrame(
        {
            "date": pd.to_datetime(["2011-01-01"]),
            "value": [9030.52],
            "series_id": ["CCUSMA02IDM618N"],
        }
    )

    def mock_load_config():
        return {
            "data_sources": {
                "data_sources": {
                    "usd_idr": {
                        "series_id": "CCUSMA02IDM618N",
                        "observation_start": "2011-01-01",
                        "observation_end": "2025-12-31",
                    },
                    "federal_funds_rate": {
                        "series_id": "FEDFUNDS",
                        "observation_start": "2011-01-01",
                        "observation_end": "2025-12-31",
                    },
                    "brent_crude_oil": {
                        "series_id": "DCOILBRENTEU",
                        "observation_start": "2011-01-01",
                        "observation_end": "2025-12-31",
                    },
                }
            }
        }

    def mock_fetch_fred_series(
        series_id,
        observation_start,
        observation_end,
        api_key=None,
    ):
        result = sample_data.copy()
        result["series_id"] = series_id
        return result

    def mock_save_snapshot(
        datasets,
        snapshot_root,
        metadata=None,
    ):
        assert set(datasets) == {
            "usd_idr",
            "federal_funds_rate",
            "brent_crude_oil",
        }
        assert metadata["provider"].startswith("Federal Reserve")
        return tmp_path / "test_snapshot"

    monkeypatch.setattr(
        "rupiah_research.data.pipeline.load_config",
        mock_load_config,
    )
    monkeypatch.setattr(
        "rupiah_research.data.pipeline.fetch_fred_series",
        mock_fetch_fred_series,
    )
    monkeypatch.setattr(
        "rupiah_research.data.pipeline.save_snapshot",
        mock_save_snapshot,
    )

    result = acquire_and_store_fred_snapshot(
        snapshot_root=tmp_path,
        api_key="test-key",
    )

    assert result == tmp_path / "test_snapshot"
