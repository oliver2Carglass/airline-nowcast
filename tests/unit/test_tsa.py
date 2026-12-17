from datetime import date
from pathlib import Path

import pytest

from airline_nowcast.ingest.tsa import parse_page

FIXTURE = Path(__file__).parent.parent / "fixtures" / "tsa_sample.html"


def test_parse_page_is_clean_and_sorted():
    df = parse_page(FIXTURE.read_text(encoding="utf-8"))
    assert list(df.columns) == ["date", "passengers"]
    assert len(df) == 3
    assert df.iloc[0].tolist() == [date(2026, 12, 5), 1893622]
    assert df.iloc[-1].tolist() == [date(2026, 12, 7), 2274775]


def test_parse_page_without_table_fails():
    with pytest.raises(ValueError):
        parse_page("<html><body>Access Denied</body></html>")
