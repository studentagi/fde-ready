"""Lab 02 Part C: load the mock CSVs into the Docker MySQL (lab02-mysql).

Usage:
    pip install pandas sqlalchemy pymysql
    python load_mysql.py <csv_dir> [port]

Uses the root account (import is a write operation). Query afterwards with the
read-only account fde_ro created in the lab steps.
"""
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

TABLES = ["users", "orders", "tickets", "wecom_chats", "dnd", "products"]
DATE_COLS = {"register_date", "order_date", "created_at", "added_at"}
NUM_COLS = {"amount", "price"}


def main() -> None:
    csv_dir = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    port = sys.argv[2] if len(sys.argv) > 2 else "3306"
    url = f"mysql+pymysql://root:lab@127.0.0.1:{port}/lab?charset=utf8mb4"
    engine = create_engine(url)

    with engine.begin() as conn:
        conn.execute(text("SET NAMES utf8mb4"))

    for name in TABLES:
        path = csv_dir / f"{name}.csv"
        if not path.exists():
            sys.exit(f"missing {path}")
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
        for col in df.columns:
            if col in NUM_COLS:
                df[col] = pd.to_numeric(df[col])
        # drop the table first so the script is idempotent
        with engine.begin() as conn:
            conn.execute(text(f"DROP TABLE IF EXISTS `{name}`"))
        df.to_sql(name, engine, if_exists="replace", index=False, method="multi")
        print(f"{name:<12} {len(df):>5} rows")


if __name__ == "__main__":
    main()
