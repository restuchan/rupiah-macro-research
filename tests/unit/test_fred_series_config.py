from rupiah_research.data.fred import FRED_SERIES


def test_usd_idr_series_is_configured():
    assert FRED_SERIES["usd_idr"] == "CCUSMA02IDM618N"


def test_all_research_series_are_configured():
    assert set(FRED_SERIES) == {
        "usd_idr",
        "federal_funds_rate",
        "brent_crude_oil",
    }
