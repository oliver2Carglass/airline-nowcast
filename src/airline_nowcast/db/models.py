import datetime as dt

from sqlmodel import Field, SQLModel


class Airline(SQLModel, table=True):
    __tablename__ = "airlines"

    id: int | None = Field(default=None, primary_key=True)
    icao: str = Field(index=True, unique=True)
    iata: str | None = None
    name: str
    country: str | None = None
    group_name: str | None = None
    business_model: str | None = None  # low_cost, network, regional, cargo
    ticker: str | None = Field(default=None, index=True)


class TsaDaily(SQLModel, table=True):
    __tablename__ = "tsa_daily"

    date: dt.date = Field(primary_key=True)
    passengers: int


class FuelPrice(SQLModel, table=True):
    __tablename__ = "fuel_prices"

    date: dt.date = Field(primary_key=True)
    series: str = Field(primary_key=True)
    value: float


class Earnings(SQLModel, table=True):
    __tablename__ = "earnings"

    symbol: str = Field(primary_key=True)
    date: dt.date = Field(primary_key=True)  # date de publication
    eps_actual: float | None = None
    eps_estimated: float | None = None  # consensus
    revenue_actual: float | None = None
    revenue_estimated: float | None = None
    last_updated: dt.date | None = None


class PriceDaily(SQLModel, table=True):
    __tablename__ = "prices_daily"

    symbol: str = Field(primary_key=True)
    date: dt.date = Field(primary_key=True)
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float
    volume: float | None = None
