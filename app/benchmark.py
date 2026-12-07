import argparse
import logging
import time
from datetime import date, timedelta

from console import DATA, connect

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")


def timed(con, start, end):
    sql = """SELECT status, COUNT(*), SUM(amount) FROM transactions
             WHERE transaction_timestamp >= ? AND transaction_timestamp < ?
             GROUP BY status"""
    begin = time.perf_counter()
    con.execute(sql, [start, end]).fetchall()
    return time.perf_counter() - begin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", required=True, type=date.fromisoformat)
    day = parser.parse_args().day
    month = day.replace(day=1)
    next_month = (month + timedelta(days=32)).replace(day=1)
    ranges = {
        "one day": (str(day), str(day + timedelta(days=1))),
        "one month": (str(month), str(next_month)),
        "full period": ("0000", "9999"),
    }
    logging.info("File: %s", DATA)
    con = connect()
    for name, (start, end) in ranges.items():
        runs = [timed(con, start, end) for _ in range(3)]
        logging.info("%s: %s sec", name, [round(r, 2) for r in runs])
    con.close()


if __name__ == "__main__":
    main()
