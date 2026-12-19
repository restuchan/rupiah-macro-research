from rupiah_research.data.fred import (
    FRED_SERIES,
    fetch_fred_series,
)

START_DATE = "2011-01-01"
END_DATE = "2025-12-31"

for variable, series_id in FRED_SERIES.items():
    dataframe = fetch_fred_series(
        series_id=series_id,
        observation_start=START_DATE,
        observation_end=END_DATE,
    )

    print(f"\n{variable} ({series_id})")
    print(dataframe.head())
    print(dataframe.tail())
    print(f"Observations: {len(dataframe)}")
    print(f"Missing values: {dataframe['value'].isna().sum()}")
