import pytest
from sqlalchemy import text

from airline_nowcast.db import engine as engine_module
from airline_nowcast.db import settings as settings_module


@pytest.fixture(autouse=True)
def clear_caches():
    settings_module.get_settings.cache_clear()
    engine_module.get_engine.cache_clear()
    yield
    settings_module.get_settings.cache_clear()
    engine_module.get_engine.cache_clear()


def test_get_session_runs_a_query(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    session_iter = engine_module.get_session()
    session = next(session_iter)
    assert session.execute(text("SELECT 1")).scalar_one() == 1
    session_iter.close()
