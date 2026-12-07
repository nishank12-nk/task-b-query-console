import sys
from pathlib import Path
import duckdb


def main():
    data_dir = Path(__file__).resolve().parent.parent / "data"
    files = sorted(data_dir.rglob("*.parquet"))
    if not files:
        sys.exit(f"ERROR: no parquet file in {data_dir}")
    src = f"read_parquet('{files[0]}')"
    print(f"File: {files[0].name}")

    con = duckdb.connect()
    checks = {
        "Schema": f"DESCRIBE SELECT * FROM {src}",
        "Sample rows": f"SELECT * FROM {src} LIMIT 5",
        "Column stats": f"SUMMARIZE SELECT * FROM {src}",
    }
    for title, sql in checks.items():
        print(f"\n=== {title} ===")
        con.sql(sql).show(max_width=200, max_rows=50)


if __name__ == "__main__":
    main()
