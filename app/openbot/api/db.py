import duckdb
from fastapi import HTTPException
import pandas as pd


def get_indicator(name: str, when: list[int]):
    with duckdb.connect(database="../../data/db.duckdb") as con:
        df = con.sql(
            f"""
                SELECT *
                FROM data
                WHERE indicator = '{name}' AND
                      year IN {when}
            """
        ).df()

    if df.empty:
        raise HTTPException(
            status_code=404, detail=f"indicator {name} not found"
        )

    # Pivot data
    df = df.pivot(
        index=[
            "year",
            "nbhd_code",
            "nbhd_label",
            "borough_code",
            "borough_label",
            "city_code",
            "city_label",
        ],
        columns="indicator",
        values="residents",
    ).reset_index()
    df.columns.name = None  # remove categories name

    return df


def get_indicators(lst: list[str], when: list[int]):
    df = pd.DataFrame()
    for name in lst:
        tmp = get_indicator(name, when)
        if df.empty:
            df = tmp
        else:
            df = df.merge(tmp, how="outer")

    return df
