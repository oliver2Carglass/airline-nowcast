from datetime import date

import pandas as pd
import pytest
from sqlmodel import Session, select

from airline_nowcast.db.engine import get_engine
from airline_nowcast.db.models import TsaDaily
from airline_nowcast.db.settings import get_settings
from airline_nowcast.ingest.tsa import save


@pytest.fixture
def session():
    get_settings.cache_clear()
    get_engine.cache_clear()
    try:
        conn = get_engine().connect()
    except Exception:
        pytest.skip("Postgres indisponible")
    trans = conn.begin()
    with Session(bind=conn) as s:
        yield s
    trans.rollback()
    conn.close()


def test_save_updates_existing_dates(session):
    df = pd.DataFrame({"date": [date(1999, 1, 1), date(1999, 1, 2)], "passengers": [100, 200]})
    assert save(df, session) == 2
    df.loc[0, "passengers"] = 150
    save(df, session)
    rows = session.exec(
        select(TsaDaily).where(TsaDaily.date < date(2000, 1, 1)).order_by(TsaDaily.date)
    ).all()
    assert [r.passengers for r in rows] == [150, 200]
