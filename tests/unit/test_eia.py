from datetime import date

import httpx

from airline_nowcast.ingest import eia


def _handler(request: httpx.Request) -> httpx.Response:
    offset = int(request.url.params["offset"])
    n = 5000 if offset == 0 else 2
    data = [{"period": "2026-01-01", "series": "X", "value": "1.5"}] * n
    return httpx.Response(200, json={"response": {"total": "5002", "data": data}})


def test_fetch_series_reads_every_page():
    client = httpx.Client(transport=httpx.MockTransport(_handler))
    assert len(eia.fetch_series(client, "clé-bidon", "X")) == 5002


def test_parse_rows_converts_sorts_and_drops_empty():
    rows = [
        {"period": "2026-12-15", "series": "X", "value": "2.712"},
        {"period": "2026-12-14", "series": "X", "value": "2.74"},
        {"period": "2026-12-13", "series": "X", "value": None},
    ]
    df = eia.parse_rows(rows)
    assert list(df.columns) == ["date", "series", "value"]
    assert df["value"].tolist() == [2.74, 2.712]
    assert df.iloc[0]["date"] == date(2026, 12, 14)
