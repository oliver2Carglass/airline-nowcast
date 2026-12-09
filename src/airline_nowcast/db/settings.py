from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    data_dir: Path = Path("data")
    fmp_api_key: str = ""
    eia_api_key: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
