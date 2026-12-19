"""Validate historical macroeconomic data acquired from FRED."""

import pandas as pd

from rupiah_research.data.fred import (
    FRED_SERIES,
    fetch_fred_series,
)

START_DATE = "2011-01-01"
END_DATE = "2025-12-31"

EXPECTED_MONTHS = pd.period_range(
    start="2011-01",
    end="2025-12",
    freq="M",
)


def validate_series(
    variable_name: str,
    series_id: str,
) -> None:
    """Acquire and validate one FRED time series."""
    print(f"\n{'=' * 60}")
    print(f"Variable: {variable_name}")
    print(f"Series ID: {series_id}")
    print("=" * 60)

    dataframe = fetch_fred_series(
        series_id=series_id,
        observation_start=START_DATE,
        observation_end=END_DATE,
    )

    actual_months = pd.PeriodIndex(
        dataframe["date"],
        freq="M",
    )

    missing_months = EXPECTED_MONTHS.difference(actual_months)

    duplicate_months = actual_months[actual_months.duplicated()]

    missing_values = int(dataframe["value"].isna().sum())

    print(f"Observations: {len(dataframe)}")
    print(f"Expected observations: {len(EXPECTED_MONTHS)}")
    print(f"Missing months: {len(missing_months)}")
    print(f"Duplicate months: {len(duplicate_months)}")
    print(f"Missing values: {missing_values}")

    print("\nFirst observations:")
    print(dataframe.head())

    print("\nLast observations:")
    print(dataframe.tail())

    if len(missing_months) > 0:
        print("\nMissing month list:")
        print([str(month) for month in missing_months])

    if not duplicate_months.empty:
        print("\nDuplicate month list:")
        print([str(month) for month in duplicate_months])

    print("\nValidation summary:")

    if (
        len(dataframe) == len(EXPECTED_MONTHS)
        and len(missing_months) == 0
        and len(duplicate_months) == 0
        and missing_values == 0
    ):
        print("PASS: Series contains all expected monthly observations.")
    else:
        print("REVIEW REQUIRED: Series has one or more data issues.")


def main() -> None:
    """Validate all configured FRED series."""
    for variable_name, series_id in FRED_SERIES.items():
        validate_series(variable_name, series_id)


if __name__ == "__main__":
    main()
