import pytest
import requests

from rupiah_research.data.acquisition import (
    DataAcquisitionError,
    fetch_url,
)


def test_fetch_url_success(monkeypatch):
    class MockResponse:
        text = "date,value\n2025-01,5.0"

        def raise_for_status(self):
            pass

    def mock_get(*args, **kwargs):
        return MockResponse()

    monkeypatch.setattr(requests, "get", mock_get)

    result = fetch_url("https://example.com/data.csv")

    assert result == "date,value\n2025-01,5.0"


def test_fetch_url_http_error(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.HTTPError("404 Not Found")

    monkeypatch.setattr(requests, "get", mock_get)

    with pytest.raises(DataAcquisitionError):
        fetch_url("https://example.com/missing.csv")


def test_fetch_url_timeout(monkeypatch):
    def mock_get(*args, **kwargs):
        raise requests.Timeout("Request timed out")

    monkeypatch.setattr(requests, "get", mock_get)

    with pytest.raises(DataAcquisitionError):
        fetch_url("https://example.com/data.csv")
