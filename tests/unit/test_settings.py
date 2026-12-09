from airline_nowcast.db.settings import Settings


def test_settings_read_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost:5432/db")
    monkeypatch.setenv("DATA_DIR", "somewhere")
    settings = Settings()
    assert settings.database_url.endswith("/db")
    assert str(settings.data_dir) == "somewhere"
