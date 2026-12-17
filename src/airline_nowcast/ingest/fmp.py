import time
from datetime import date

import httpx
import pandas as pd
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from airline_nowcast.db.engine import get_engine
from airline_nowcast.db.models import Earnings, PriceDaily
from airline_nowcast.db.settings import get_settings

BASE = "https://financialmodelingprep.com/stable/"
PAUSE = 0.3
RETRY_WAIT = 10
EARNINGS_LIMIT = 1000
PRICE_START = "1990-01-01"
WINDOW_YEARS = 10  # FMP renvoie au plus 5000 lignes par appel
MAX_ROWS = 5000
AIRLINES = ["AAL", "DAL", "UAL", "LUV", "RYAAY", "AF.PA", "IAG.L", "LHA.DE", "EZJ.L", "WIZZ.L"]
OTHER_PRICES = ["EURUSD"]


def _get(client: httpx.Client, path: str, params: dict, retries: int = 3):
    """Appelle FMP ; réessaie si délai dépassé, erreur serveur ou trop de requêtes."""
    for attempt in range(1, retries + 1):
        try:
            r = client.get(BASE + path, params=params)
        except httpx.TimeoutException:
            if attempt == retries:
                raise
        else:
            if r.status_code < 500 and r.status_code != 429:
                if r.status_code >= 400:
                    raise RuntimeError(f"FMP a répondu {r.status_code}")
                data = r.json()
                if isinstance(data, dict):  # FMP signale parfois une erreur avec un statut 200
                    raise RuntimeError(f"FMP : {str(data)[:150]}")
                time.sleep(PAUSE)
                return data
            if attempt == retries:
                raise RuntimeError(f"FMP a répondu {r.status_code}")
        time.sleep(RETRY_WAIT * attempt)
    raise RuntimeError("inatteignable")


def fetch_earnings(client: httpx.Client, api_key: str, symbol: str) -> list[dict]:
    rows = _get(client, "earnings", {"symbol": symbol, "limit": EARNINGS_LIMIT, "apikey": api_key})
    if len(rows) >= EARNINGS_LIMIT:
        raise RuntimeError(f"{symbol} : historique peut-être tronqué ({len(rows)} lignes)")
    return rows


def fetch_prices(client: httpx.Client, api_key: str, symbol: str) -> list[dict]:
    """Télécharge les cours par fenêtres de 10 ans (FMP plafonne à 5000 lignes)."""
    rows: list[dict] = []
    for year in range(int(PRICE_START[:4]), date.today().year + 1, WINDOW_YEARS):
        params = {
            "symbol": symbol,
            "from": f"{year}-01-01",
            "to": f"{year + WINDOW_YEARS - 1}-12-31",
            "apikey": api_key,
        }
        batch = _get(client, "historical-price-eod/full", params)
        if len(batch) >= MAX_ROWS:
            raise RuntimeError(f"{symbol} : fenêtre {year} tronquée ({len(batch)} lignes)")
        rows.extend(batch)
    return rows


def parse_earnings(rows: list[dict], symbol: str) -> pd.DataFrame:
    cols = ["date", "epsActual", "epsEstimated", "revenueActual", "revenueEstimated", "lastUpdated"]
    df = pd.DataFrame(rows).reindex(columns=cols)
    out = pd.DataFrame(
        {
            "symbol": symbol,
            "date": pd.to_datetime(df["date"]).dt.date,
            "eps_actual": pd.to_numeric(df["epsActual"], errors="coerce"),
            "eps_estimated": pd.to_numeric(df["epsEstimated"], errors="coerce"),
            "revenue_actual": pd.to_numeric(df["revenueActual"], errors="coerce"),
            "revenue_estimated": pd.to_numeric(df["revenueEstimated"], errors="coerce"),
            "last_updated": pd.to_datetime(df["lastUpdated"], errors="coerce").dt.date,
        }
    )
    return out.sort_values("date").drop_duplicates("date").reset_index(drop=True)


def parse_prices(rows: list[dict], symbol: str) -> pd.DataFrame:
    cols = ["date", "open", "high", "low", "close", "volume"]
    df = pd.DataFrame(rows).reindex(columns=cols)
    out = pd.DataFrame({"symbol": symbol, "date": pd.to_datetime(df["date"]).dt.date})
    for col in cols[1:]:
        out[col] = pd.to_numeric(df[col], errors="coerce")
    out = out.dropna(subset=["close"])
    return out.sort_values("date").drop_duplicates("date").reset_index(drop=True)


def _records(df: pd.DataFrame) -> list[dict]:
    """Lignes prêtes pour la base : les valeurs absentes deviennent NULL (pas NaN)."""
    return df.astype(object).where(df.notna(), None).to_dict("records")


def upsert(session: Session, model, df: pd.DataFrame, keys: list[str], chunk: int = 2000) -> int:
    rows = _records(df)
    columns = [c for c in df.columns if c not in keys]
    for i in range(0, len(rows), chunk):
        stmt = insert(model.__table__).values(rows[i : i + chunk])
        stmt = stmt.on_conflict_do_update(
            index_elements=keys,
            set_={c: stmt.excluded[c] for c in columns},
        )
        session.execute(stmt)
    session.commit()
    return len(rows)


def main() -> None:
    api_key = get_settings().fmp_api_key
    if not api_key:
        raise SystemExit("FMP_API_KEY manquante dans .env")
    keys = ["symbol", "date"]
    with httpx.Client(timeout=60) as client, Session(get_engine()) as session:
        for symbol in AIRLINES:
            earnings = parse_earnings(fetch_earnings(client, api_key, symbol), symbol)
            prices = parse_prices(fetch_prices(client, api_key, symbol), symbol)
            n_e = upsert(session, Earnings, earnings, keys)
            n_p = upsert(session, PriceDaily, prices, keys)
            print(f"{symbol} : {n_e} résultats, {n_p} cours (dès {prices['date'].min()})")
        for symbol in OTHER_PRICES:
            prices = parse_prices(fetch_prices(client, api_key, symbol), symbol)
            print(f"{symbol} : {upsert(session, PriceDaily, prices, keys)} cours")


if __name__ == "__main__":
    main()
