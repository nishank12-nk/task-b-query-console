import logging

import duckdb

from console import BASE, DATA, MEMORY_LIMIT, TMP

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")


def main():
    out = BASE / "output" / "transactions_sorted.parquet"
    part = out.with_suffix(".part")
    TMP.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"SET memory_limit='{MEMORY_LIMIT}'")
    con.execute(f"SET temp_directory='{TMP}'")
    logging.info("Sorting %s", DATA)
    con.execute(f"""COPY (SELECT * FROM read_parquet('{DATA}')
                    ORDER BY transaction_timestamp)
                    TO '{part}' (FORMAT parquet, COMPRESSION snappy)""")
    con.close()
    part.replace(out)
    logging.info("Written %s", out)


if __name__ == "__main__":
    main()
