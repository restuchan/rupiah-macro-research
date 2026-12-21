"""Tests for independently computed EDA statistics."""

import numpy as np
import pandas as pd
import pytest

from rupiah_research.analysis.eda_statistics import (
    VARIABLES,
    correlation_tables,
    descriptive_statistics,
    distribution_summary,
    missing_data_summary,
)


@pytest.fixture
def data():
    dates = pd.date_range("2011-01-01", periods=5, freq="MS", name="date")
    return pd.DataFrame(
        {name: [1.0, 2.0, 3.0, 4.0, 20.0] for name in VARIABLES}, index=dates
    )


def test_descriptive_and_distribution(data):
    stats = descriptive_statistics(data)
    assert stats.loc["usd_idr", "mean"] == 6
    assert stats.loc["usd_idr", "std"] == pytest.approx(data.usd_idr.std(ddof=1))
    summary = distribution_summary(data)
    row = summary.loc["usd_idr"]
    assert row.q25 == 2 and row.q75 == 4 and row.iqr == 2
    assert row.potential_outliers == 1
    assert row.outlier_dates == "2011-05-01"
    assert row.skewness == pytest.approx(data.usd_idr.skew())
    assert row.excess_kurtosis == pytest.approx(data.usd_idr.kurt())
    assert len(data) == 5


def test_constant_and_insufficient_statistics(data):
    data["usd_idr"] = 1.0
    data["brent_price"] = np.nan
    data.loc[data.index[0], "brent_price"] = 2.0
    stats = descriptive_statistics(data)
    summary = distribution_summary(data)
    assert stats.loc["usd_idr", "std"] == 0
    assert pd.isna(stats.loc["brent_price", "std"])
    assert pd.isna(summary.loc["usd_idr", "skewness"])
    assert pd.isna(summary.loc["brent_price", "excess_kurtosis"])


def test_pairwise_correlations_and_counts(data):
    data["usd_idr_return"] = [1, 2, 3, 4, 5]
    data["fed_funds_change"] = [5, 4, 3, 2, np.nan]
    data["brent_log_change"] = [2, 2, 2, 2, 2]
    matrices, counts = correlation_tables(data)
    for matrix in matrices.values():
        assert matrix.loc["usd_idr_return", "fed_funds_change"] == pytest.approx(-1)
        assert pd.isna(matrix.loc["brent_log_change", "brent_log_change"])
    assert counts.loc["usd_idr_return", "fed_funds_change"] == 4
    assert counts.loc["brent_log_change", "brent_log_change"] == 5


def test_missingness_classification(data):
    data["usd_idr_return"] = [np.nan, 1, np.nan, np.nan, np.nan]
    data.loc[data.index[2], "usd_idr"] = np.nan
    summary, details = missing_data_summary(data)
    assert summary.loc["usd_idr", "level_gap"] == 1
    assert summary.loc["usd_idr_return", "initial_difference"] == 1
    assert summary.loc["usd_idr_return", "propagated_gap"] == 2
    assert summary.loc["usd_idr_return", "unexpected_missing"] == 1
    assert details["usd_idr_return"]["dates"]["2011-04-01"] == "propagated_gap"
    assert details["usd_idr_return"]["intervals"][-1]["months"] == 3


def test_empty_values_and_invalid_multiplier(data):
    data.loc[:, :] = np.nan
    assert distribution_summary(data).potential_outliers.sum() == 0
    matrices, counts = correlation_tables(data)
    assert matrices["pearson"].isna().all().all()
    assert counts.to_numpy().sum() == 0
    with pytest.raises(ValueError, match="multiplier"):
        distribution_summary(data, 0)
