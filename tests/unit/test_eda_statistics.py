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
    assert stats.loc["usd_idr", "std"] == pytest.approx(7.905694150420948)
    assert stats.loc["usd_idr", "median"] == 3
    summary = distribution_summary(data)
    row = summary.loc["usd_idr"]
    assert row.q25 == 2 and row.q75 == 4 and row.iqr == 2
    assert row.potential_outliers == 1
    assert row.outlier_dates == "2011-05-01"
    assert row.skewness == pytest.approx(2.125050587633151)
    assert row.excess_kurtosis == pytest.approx(4.60608)
    assert row.lower_fence == -1
    assert row.upper_fence == 7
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


def test_spearman_preserves_decimal_ties_without_mutating_input(data):
    data["usd_idr_return"] = [1, 2, 3, 4, 5]
    data["fed_funds_change"] = [0.1, 0.10000000000000002, 0.2, 0.3, 0.30000000000000004]
    data.loc[data.index[-1], "brent_log_change"] = np.nan
    original = data.copy(deep=True)
    matrices, counts = correlation_tables(data, {"fed_funds_change": 2})
    assert data["fed_funds_change"].round(2).rank().tolist() == [1.5, 1.5, 3, 4.5, 4.5]
    assert matrices["spearman"].loc[
        "usd_idr_return", "fed_funds_change"
    ] == pytest.approx(0.9486832980505138)
    assert counts.loc["fed_funds_change", "brent_log_change"] == 4
    pd.testing.assert_frame_equal(data, original)


def test_pearson_uses_original_values(data):
    data["usd_idr_return"] = [1, 2, 3, 4, 5]
    data["fed_funds_change"] = [0.104, 0.1, 0.2, 0.3, 0.3]
    matrices, _ = correlation_tables(data)
    assert matrices["pearson"].loc[
        "usd_idr_return", "fed_funds_change"
    ] == pytest.approx(0.9453829805559875)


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
