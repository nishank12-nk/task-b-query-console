# Assumptions
- Successful means status = 'completed'.
- Active account: at least one completed transaction in that month.
- Failure rate: failed / all transactions (pending and reversed included).
- Amounts in different currencies are not added; no exchange rates are given.
- Top 10 accounts are ranked per currency.
- Timestamps are stored as text with no time zone; used as they are.
- All transaction types count towards value (debits and credits are not netted).
- Negative balance_after values are kept as valid.

