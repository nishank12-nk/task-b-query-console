# Performance

Laptop: 7.6 GB RAM, 8 cores. DuckDB limit 2 GB. Test day: 2025-03-15.
Times in seconds, 3 runs each.

| Range | Original | Sorted by timestamp |
|---|---|---|
| One day | 1.04 / 1.28 / 1.05 | 0.38 / 0.09 / 0.03 |
| One month | 1.11 / 1.06 / 1.02 | 0.36 / 0.15 / 0.09 |
| Full period | 0.26 / 0.28 / 0.28 | 0.89 / 0.25 / 0.20 |

## Observation
The row groups checked in the original file each span the whole date range,
so a one-day filter cannot skip them. After sorting, min/max statistics let
DuckDB skip row groups. Later runs also benefit from caching.
Sorting took about 88 s once; size went from 1.5 GB to 1.4 GB.

## Options
| Approach | Benefit | Trade-off |
|---|---|---|
| Sorted single file (measured) | Simple, fast date filters | Extra copy, re-sort for new data |
| Partition by month (not measured) | Add or replace one month easily | Still needs sorting inside a month for day queries |
| Partition by day (not measured) | Reads only that day | About 943 small files, slower full scans |
| DuckDB table file (not measured) | Native storage | Extra load step, not direct Parquet |
| Daily summary table (not measured) | Very fast for fixed reports | Must be refreshed, no row detail |

## Required queries (original file, one run each)
| Query | Rows | Seconds |
|---|---|---|
| Q1 | 6 | 2.41 |
| Q2 | 31 | 10.68 |
| Q3 | 14 | 0.33 |
| Q4 | 60 | 15.88 |
| Q5 | 31 | 1.64 |

## Why the full period was faster than one day (original file)
Likely reason: every row satisfies the full-period range, so DuckDB can drop
the timestamp filter using file statistics and skip reading that text column.
For one day or one month it must read and compare the timestamp of each row.
This was not confirmed with a query plan.
