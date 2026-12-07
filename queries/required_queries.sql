-- Q1: successful transactions in a month (change the month)
WITH p AS (SELECT '2025-03' AS month)
SELECT currency, COUNT(*) AS txn_count, ROUND(SUM(amount), 2) AS total_value
FROM transactions, p
WHERE status = 'completed' AND left(transaction_timestamp, 7) = p.month
GROUP BY currency
ORDER BY currency;

-- Q2: active accounts per month
SELECT left(transaction_timestamp, 7) AS month,
       COUNT(DISTINCT account_id) AS active_accounts
FROM transactions
WHERE status = 'completed'
GROUP BY month
ORDER BY month;

-- Q3: failure rate per merchant category
SELECT merchant_category,
       COUNT(*) AS total,
       COUNT(*) FILTER (WHERE status = 'failed') AS failed,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'failed') / COUNT(*), 3) AS failure_pct
FROM transactions
GROUP BY merchant_category
ORDER BY failure_pct DESC;

-- Q4: top 10 accounts by successful value, per currency
SELECT currency, account_id,
       ROUND(SUM(amount), 2) AS total_value,
       row_number() OVER (PARTITION BY currency
                          ORDER BY SUM(amount) DESC, account_id) AS rnk
FROM transactions
WHERE status = 'completed'
GROUP BY currency, account_id
QUALIFY rnk <= 10
ORDER BY currency, rnk;

-- Q5: daily transaction count for a month (change the month)
WITH p AS (SELECT '2025-03' AS month)
SELECT left(transaction_timestamp, 10) AS day, COUNT(*) AS txn_count
FROM transactions, p
WHERE left(transaction_timestamp, 7) = p.month
GROUP BY day
ORDER BY day;
