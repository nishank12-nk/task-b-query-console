from pathlib import Path
import duckdb


def main():
    path = Path(__file__).resolve().parent.parent / "data" / "transactions_50M.parquet"
    src = f"read_parquet('{path}')"
    con = duckdb.connect()
    checks = {
        "status": f"SELECT status, COUNT(*) AS n FROM {src} GROUP BY 1 ORDER BY 2 DESC",
        "type": f"SELECT transaction_type, COUNT(*) AS n, MIN(amount), MAX(amount) FROM {src} GROUP BY 1",
        "currency": f"SELECT currency, COUNT(*) AS n, MEDIAN(amount) FROM {src} GROUP BY 1",
        "category": f"SELECT merchant_category, COUNT(*) AS n FROM {src} GROUP BY 1 ORDER BY 2 DESC",
        "duplicate ids": f"SELECT COUNT(*) - COUNT(DISTINCT transaction_id) AS duplicates FROM {src}",
        "row group order": f"""SELECT row_group_id, stats_min_value, stats_max_value
            FROM parquet_metadata('{path}')
            WHERE path_in_schema = 'transaction_timestamp'
            ORDER BY row_group_id LIMIT 10""",
    }
    for title, sql in checks.items():
        print(f"\n=== {title} ===")
        con.sql(sql).show(max_rows=50)


if __name__ == "__main__":
    main()
