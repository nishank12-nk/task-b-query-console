# Task B: Transaction Query Console
Streamlit page that runs read-only SQL with DuckDB on a 50M row Parquet file.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
hf download ziadatalabs/FreeFinancialTransactions50M --repo-type dataset --local-dir data
streamlit run app/console.py --server.address localhost
```
Open http://localhost:8501. The table name is `transactions`.
Run queries from `queries/required_queries.sql` one at a time.
For Q1 and Q5, change the month value.

## Optional settings
TXN_FILE, DUCKDB_MEMORY (default 2GB), QUERY_TIMEOUT (default 120 s)

## Performance test
```bash
python app/reorganise.py
python app/benchmark.py --day YYYY-MM-DD
TXN_FILE=$PWD/output/transactions_sorted.parquet python app/benchmark.py --day YYYY-MM-DD
```

## Safety
Only a single SELECT is accepted, external file access is disabled,
settings are locked, and at most 1000 rows are shown.

## Memory limit
The laptop has 7.6 GB RAM with about 3.6 GB available, so 2 GB leaves room
for other programs. Larger operations can spill to disk (max 5 GB).
The limit is per query connection.

## Notes
See docs/assumptions.md and docs/performance.md.
