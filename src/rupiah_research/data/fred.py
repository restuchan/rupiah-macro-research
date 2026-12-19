"""FRED data acquisition utilities."""

import json
import os
from typing import Any

import pandas as pd
from dotenv import load_dotenv

from rupiah_research.data.acquisition import (
    DataAcquisitionError,
    fetch_url,
)

load_dotenv()

FRED_OBSERVATIONS_URL = "https://api.stlouisfed.org/fred/series/observations"

USD_IDR_SERIES_ID = "CCUSMA02IDM618N"

FRED_SERIES = {
    "usd_idr": USD_IDR_SERIES_ID,
    "federal_funds_rate": "FEDFUNDS",
    "brent_crude_oil": "DCOILBRENTEU",
}

MONTHLY_AVERAGE_SERIES = {
    "DCOILBRENTEU",
}


def fetch_fred_series(
    series_id: str,
    observation_start: str,
    observation_end: str,
    api_key: str | None = None,
) -> pd.DataFrame:
    """Retrieve and parse observations from the FRED API."""
    key = api_key or os.getenv("FRED_API_KEY")

    if not key:
        raise DataAcquisitionError("FRED_API_KEY is not configured.")

    if not isinstance(series_id, str) or not series_id.strip():
        raise DataAcquisitionError("FRED series ID cannot be empty.")

    if observation_start > observation_end:
        raise DataAcquisitionError("Observation start date must not exceed end date.")

    params: dict[str, Any] = {
        "series_id": series_id,
        "api_key": key,
        "file_type": "json",
        "observation_start": observation_start,
        "observation_end": observation_end,
    }

    if series_id in MONTHLY_AVERAGE_SERIES:
        params["frequency"] = "m"
        params["aggregation_method"] = "avg"

    response_text = fetch_url(
        FRED_OBSERVATIONS_URL,
        params=params,
    )

    try:
        payload = json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise DataAcquisitionError("FRED returned an invalid JSON response.") from exc

    if not isinstance(payload, dict):
        raise DataAcquisitionError("FRED returned an invalid response structure.")

    if "error_message" in payload:
        raise DataAcquisitionError(f"FRED API error: {payload['error_message']}")

    observations = payload.get("observations")

    if not isinstance(observations, list):
        raise DataAcquisitionError("FRED response does not contain valid observations.")

    if not observations:
        raise DataAcquisitionError(f"No observations returned for {series_id}.")

    dataframe = pd.DataFrame(observations)

    required_columns = {"date", "value"}

    if not required_columns.issubset(dataframe.columns):
        raise DataAcquisitionError("FRED observations are missing required columns.")

    dataframe["date"] = pd.to_datetime(
        dataframe["date"],
        errors="coerce",
    )

    dataframe["value"] = pd.to_numeric(
        dataframe["value"].replace(".", pd.NA),
        errors="coerce",
    )

    if dataframe["date"].isna().any():
        raise DataAcquisitionError("FRED returned invalid observation dates.")

    dataframe["series_id"] = series_id

    dataframe = dataframe[["date", "value", "series_id"]].sort_values("date")

    return dataframe.reset_index(drop=True)
