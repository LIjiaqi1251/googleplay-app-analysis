"""Load the cleaned dataset into MySQL and run Python/SQL cross-checks."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import pymysql
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "data2.csv"

load_dotenv(PROJECT_ROOT / ".env")


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {name}. "
            "Copy .env.example to .env and fill in your database settings."
        )
    return value


def get_engine() -> Engine:
    """Return a SQLAlchemy engine for writing DataFrames to MySQL."""
    return create_engine(
        URL.create(
            "mysql+pymysql",
            username=_required_env("DB_USER"),
            password=_required_env("DB_PASSWORD"),
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=_required_env("DB_NAME"),
            query={"charset": "utf8mb4"},
        )
    )


def get_connection() -> pymysql.connections.Connection:
    """Return a PyMySQL connection for read-only SQL checks."""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=_required_env("DB_USER"),
        password=_required_env("DB_PASSWORD"),
        database=_required_env("DB_NAME"),
        charset="utf8mb4",
    )


def upload(df: pd.DataFrame, table_name: str) -> None:
    """Replace a MySQL table with the supplied DataFrame."""
    df.to_sql(table_name, get_engine(), if_exists="replace", index=False)
    print(f"Imported {len(df):,} rows into table '{table_name}'.")


def run_sql(sql: str) -> pd.DataFrame:
    """Execute a SQL query and return the result as a DataFrame."""
    connection = get_connection()
    try:
        return pd.read_sql_query(sql, connection)
    finally:
        connection.close()


def cross_check(
    sql_df: pd.DataFrame,
    py_df: pd.DataFrame,
    key: str,
    columns: list[str],
) -> pd.DataFrame:
    """Compare SQL and pandas aggregates and return absolute differences."""
    merged = pd.merge(
        sql_df,
        py_df,
        on=key,
        how="outer",
        suffixes=("_sql", "_py"),
    )
    for column in columns:
        merged[f"{column}_diff"] = (
            merged[f"{column}_sql"] - merged[f"{column}_py"]
        ).abs()
    return merged.sort_values(columns[0] + "_diff", ascending=False)


def main() -> None:
    df_clean = pd.read_csv(DATA_PATH)
    upload(df_clean, "apps")

    sql_genre = run_sql(
        "SELECT genre, COUNT(*) AS app_cnt FROM apps GROUP BY genre"
    )
    py_genre = df_clean.groupby("genre").size().reset_index(name="app_cnt")
    print("\nGenre count cross-check:")
    print(cross_check(sql_genre, py_genre, "genre", ["app_cnt"]).head())

    sql_tier = run_sql(
        """
        SELECT installs_tier, ROUND(AVG(score), 3) AS avg_score
        FROM apps
        WHERE ratings >= 1000
        GROUP BY installs_tier
        """
    )
    py_tier = (
        df_clean.loc[df_clean["ratings"] >= 1000]
        .groupby("installs_tier", as_index=False)["score"]
        .mean()
        .rename(columns={"score": "avg_score"})
    )
    py_tier["avg_score"] = py_tier["avg_score"].round(3)
    print("\nInstall-tier score cross-check:")
    print(cross_check(sql_tier, py_tier, "installs_tier", ["avg_score"]).head())


if __name__ == "__main__":
    main()
