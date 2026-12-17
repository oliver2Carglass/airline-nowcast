import time

import httpx
import pandas as pd
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from airline_nowcast.db.engine import get_engine
from airline_nowcast.db.models import FuelPrice
from airline_nowcast.db.settings import get_settings

URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"
PAGE = 5000
RETRY_WAIT = 10
SERIES = {
    "EER_EPJK_PF4_RGC_DPG": "Kérosène US Gulf Coast ($/gal)",
    "RBRTE": "Brent ($/baril)",
    "RWTC": "WTI ($/baril)",
}


def _get(client: httpx.Client, params: dict, retries: int = 3) -> dict:
    """Appelle l'API ; réessaie en cas de délai dépassé ou d'erreur serveur."""
    for attempt in range(1, retries + 1):
        try:
            r = client.get(URL, params=params)
        except httpx.TimeoutException:
            if attempt == retries:
                raise
        else:
            if r.status_code < 500 and r.status_code != 429:
                if r.status_code >= 400:
                    raise RuntimeError(f"EIA a répondu {r.status_code}")
                return r.json()
            if attempt == retries:
                raise RuntimeError(f"EIA a répondu {r.status_code}")
        time.sleep(RETRY_WAIT * attempt)
    raise RuntimeError("inatteignable")


def fetch_series(client: httpx.Client, api_key: str, series: str) -> list[dict]:
    """Télécharge toutes les lignes d'une série, page par page."""
    rows: list[dict] = []
    offset = 0
    while True:
        params = {
            "api_key": api_key,
            "frequency": "daily",
            "data[0]": "value",
            "facets[series][]": [series],
            "sort[0][column]": "period",
            "sort[0][direction]": "asc",
            "offset": offset,
            "length": PAGE,
        }
        response = _get(client, params)["response"]
        batch = response["data"]
        rows.extend(batch)
        offset += PAGE
        if not batch or offset >= int(response["total"]):
            return rows


def parse_rows(rows: list[dict]) -> pd.DataFrame:
    """Garde date, série et valeur (convertie en nombre), triées, sans doublon."""
    df = pd.DataFrame(rows, columns=["period", "series", "value"])
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(df["period"], format="%Y-%m-%d").dt.date,
            "series": df["series"],
            "value": pd.to_numeric(df["value"], errors="coerce"),
        }
    )
    out = out.dropna(subset=["value"])
    out = out.sort_values(["series", "date"]).drop_duplicates(["series", "date"])
    return out.reset_index(drop=True)


def save(df: pd.DataFrame, session: Session, chunk: int = 5000) -> int:
    """Enregistre en base ; met à jour les couples (date, série) déjà présents."""
    rows = df.to_dict("records")
    for i in range(0, len(rows), chunk):
        stmt = insert(FuelPrice.__table__).values(rows[i : i + chunk])
        stmt = stmt.on_conflict_do_update(
            index_elements=["date", "series"],
            set_={"value": stmt.excluded.value},
        )
        session.execute(stmt)
    session.commit()
    return len(rows)


def main() -> None:
    api_key = get_settings().eia_api_key
    if not api_key:
        raise SystemExit("EIA_API_KEY manquante dans .env")
    with httpx.Client(timeout=120) as client, Session(get_engine()) as session:
        for series, label in SERIES.items():
            df = parse_rows(fetch_series(client, api_key, series))
            print(f"{label} : {save(df, session)} lignes")


if __name__ == "__main__":
    main()
