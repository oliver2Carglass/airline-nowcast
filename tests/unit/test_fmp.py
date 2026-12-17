from datetime import date

import httpx
import pytest

from airline_nowcast.ingest import fmp


def test_parse_earnings_keeps_future_quarter_and_uses_null():
    rows = [
        {
            "symbol": "AAL",
            "date": "2027-01-26",
            "epsActual": None,
            "epsEstimated": -0.74,
            "revenueActual": None,
            "revenueEstimated": 16894740000,
            "lastUpdated": "2026-12-16",
        },
        {
            "symbol": "AAL",
            "date": "2026-10-22",
            "epsActual": 0.5,
            "epsEstimated": 0.4,
            "revenueActual": 1.0,
            "revenueEstimated": 1.0,
            "lastUpdated": "2026-10-23",
        },
    ]
    df = fmp.parse_earnings(rows, "AAL")
    assert df["date"].tolist() == [date(2026, 10, 22), date(2027, 1, 26)]
    records = fmp._records(df)
    assert records[0]["eps_actual"] == 0.5
    assert records[1]["eps_actual"] is None


def test_parse_prices_sorts_and_drops_rows_without_close():
    rows = [
        {"date": "2026-12-15", "open": 1, "high": 2, "low": 1, "close": 1.5, "volume": 10},
        {"date": "2026-12-14", "open": 1, "high": 2, "low": 1, "close": None, "volume": 10},
        {"date": "2026-12-13", "open": 1, "high": 2, "low": 1, "close": 1.2, "volume": 10},
    ]
    df = fmp.parse_prices(rows, "AAL")
    assert df["date"].tolist() == [date(2026, 12, 13), date(2026, 12, 15)]


def test_fetch_earnings_refuses_truncated_history(monkeypatch):
    monkeypatch.setattr(fmp, "PAUSE", 0)

    def handler(request):
        return httpx.Response(200, json=[{"date": "2020-01-01"}] * 1000)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    with pytest.raises(RuntimeError):
        fmp.fetch_earnings(client, "clé-bidon", "AAL")


def test_fetch_prices_reads_every_window(monkeypatch):
    monkeypatch.setattr(fmp, "PAUSE", 0)
    calls = []

    def handler(request):
        calls.append(request.url.params["from"])
        return httpx.Response(200, json=[{"date": "2020-01-02", "close": 1}])

    client = httpx.Client(transport=httpx.MockTransport(handler))
    rows = fmp.fetch_prices(client, "clé-bidon", "AAL")
    assert len(rows) == len(calls) == len(range(1990, date.today().year + 1, 10))
