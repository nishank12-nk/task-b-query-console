import logging
import os
import threading
import time
from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
DATA = Path(os.getenv("TXN_FILE", BASE / "data" / "transactions_50M.parquet"))
TMP = BASE / "output" / "tmp"
MEMORY_LIMIT = os.getenv("DUCKDB_MEMORY", "2GB")
TIMEOUT_SEC = int(os.getenv("QUERY_TIMEOUT", "120"))
MAX_ROWS = 1000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def connect():
    TMP.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
    con.execute(f"SET temp_directory='{TMP}'")
    con.execute("SET max_temp_directory_size='5GB'")
    con.execute(f"SET allowed_paths=['{DATA}']")
    con.execute("SET enable_external_access=false")
    con.execute(f"CREATE VIEW transactions AS SELECT * FROM read_parquet('{DATA}')")
    con.execute("SET lock_configuration=true")
    return con


def run_query(sql):
    con = connect()
    timer = threading.Timer(TIMEOUT_SEC, con.interrupt)
    try:
        statements = con.extract_statements(sql)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            raise ValueError("Sirf ek SELECT query allowed hai.")
        timer.start()
        start = time.perf_counter()
        cursor = con.execute(statements[0].query)
        rows = cursor.fetchmany(MAX_ROWS)
        elapsed = time.perf_counter() - start
        names = [col[0] for col in cursor.description]
        columns = [n if names.count(n) == 1 else f"{n}_{i}" for i, n in enumerate(names)]
        return pd.DataFrame(rows, columns=columns), elapsed
    finally:
        timer.cancel()
        con.close()


def main():
    st.title("Transaction Query Console")
    if not DATA.is_file():
        logging.error("Data file missing: %s", DATA)
        st.error(f"Data file nahi mili: {DATA}")
        return
    sql = st.text_area("SQL (table: transactions)", "SELECT * FROM transactions LIMIT 10", height=200)
    if st.button("Run"):
        try:
            result, elapsed = run_query(sql)
            logging.info("OK %.2fs: %s", elapsed, sql)
            st.success(f"{elapsed:.2f} sec, {len(result)} rows (max {MAX_ROWS})")
            st.dataframe(result)
        except Exception as exc:
            logging.error("FAILED: %s | %s", exc, sql)
            st.error(str(exc))


if __name__ == "__main__":
    main()
