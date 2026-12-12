from io import StringIO

import pandas as pd
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import Session

from airline_nowcast.db.models import TsaDaily


def parse_page(html: str) -> pd.DataFrame:
    """Extrait le tableau Date / Numbers d'une page TSA, trié par date."""
    tables = pd.read_html(StringIO(html), thousands=",", flavor="lxml")
    if len(tables) != 1:
        raise ValueError(f"1 tableau attendu, {len(tables)} trouvés")
    df = tables[0]
    if list(df.columns) != ["Date", "Numbers"]:
        raise ValueError(f"colonnes inattendues : {list(df.columns)}")
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(df["Date"], format="%m/%d/%Y").dt.date,
            "passengers": df["Numbers"].astype("int64"),
        }
    )
    return out.sort_values("date").drop_duplicates("date").reset_index(drop=True)


def save(df: pd.DataFrame, session: Session) -> int:
    """Enregistre les lignes en base ; met à jour les dates déjà présentes."""
    rows = df.to_dict("records")
    if not rows:
        return 0
    stmt = insert(TsaDaily.__table__).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["date"],
        set_={"passengers": stmt.excluded.passengers},
    )
    session.execute(stmt)
    session.commit()
    return len(rows)
