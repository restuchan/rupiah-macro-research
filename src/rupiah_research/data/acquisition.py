"""HTTP utilities for acquiring external research datasets."""

from typing import Any

import requests


class DataAcquisitionError(Exception):
    """Raised when external data acquisition fails."""


DEFAULT_TIMEOUT = 30


def fetch_url(
    url: str,
    params: dict[str, Any] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> str:
    """Fetch text content from an HTTP endpoint."""
    try:
        response = requests.get(
            url,
            params=params,
            timeout=timeout,
        )
        response.raise_for_status()

    except requests.RequestException as exc:
        raise DataAcquisitionError(
            f"Failed to retrieve data from {url}: {exc}"
        ) from exc

    return response.text
