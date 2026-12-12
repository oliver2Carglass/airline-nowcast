from io import StringIO

import pandas as pd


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
