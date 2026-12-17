-- File: sql/analysis/E_money_movement.sql
-- Area E: how money moves. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- E1: share of all transactions carried by each channel
SELECT channel, COUNT(*) AS txns,                            -- one row per channel
  ROUND(100.0 * COUNT(*) /                                   -- this channel
    (SELECT COUNT(*) FROM v_transactions), 2) AS share_pct   -- of all rows
FROM v_transactions                                          -- clean transactions
GROUP BY channel                                             -- nine channels
ORDER BY txns DESC;                                          -- largest first

-- E2: transactions and debit spend in each month
SELECT SUBSTR(txn_date, 1, 7) AS month,          -- year and month
  COUNT(*) AS txns,                              -- all transactions
  SUM(CASE WHEN direction = 'Debit'              -- debits only
    THEN amount_inr ELSE 0 END) AS debit_inr     -- rupees out
FROM v_transactions                              -- clean transactions
GROUP BY month                                   -- nine months
ORDER BY month;                                  -- oldest first

-- E3: average debit amount in each segment
SELECT c.segment,                                -- the five segments
  ROUND(AVG(t.amount_inr)) AS avg_debit          -- rupees per debit
FROM v_transactions t JOIN v_customers c         -- the transaction's
  ON c.customer_id = t.customer_id               -- customer
WHERE t.direction = 'Debit'                      -- money out only
GROUP BY c.segment                               -- one row each
ORDER BY avg_debit DESC;                         -- highest first

-- E4: the five spending categories that take the most money
SELECT merchant_category,                                -- what it was for
  SUM(amount_inr) AS debit_inr,                          -- rupees out
  ROUND(100.0 * SUM(amount_inr) / (SELECT SUM(amount_inr) -- of all debit
    FROM v_transactions WHERE direction = 'Debit'), 2)   -- rupees
    AS share_pct                                         -- the share
FROM v_transactions WHERE direction = 'Debit'            -- money out only
GROUP BY merchant_category                               -- one row each
ORDER BY debit_inr DESC                                  -- largest first
LIMIT 5;                                                 -- the top five

-- E5: median and mean debit
WITH d AS (SELECT amount_inr,                            -- debit amounts
    ROW_NUMBER() OVER (ORDER BY amount_inr) AS rn,       -- position in order
    COUNT(*) OVER () AS n                                -- how many debits
  FROM v_transactions                                    -- clean transactions
  WHERE direction = 'Debit')                             -- money out only
SELECT AVG(amount_inr) AS median_inr,                    -- the middle value
  (SELECT ROUND(AVG(amount_inr), 2) FROM d) AS mean_inr  -- the average
FROM d WHERE rn IN ((n + 1) DIV 2, (n + 2) DIV 2);       -- middle row(s)

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- E1.P: share of transactions in the five largest merchant categories
SELECT merchant_category, COUNT(*) AS txns,      -- category and count
  ROUND(100.0 * COUNT(*)                         -- its count times 100
  / SUM(COUNT(*)) OVER (), 1) AS share_pct       -- over the grand total
FROM v_transactions                              -- one row is one transaction
GROUP BY merchant_category                       -- one row per category
ORDER BY txns DESC                               -- largest first
LIMIT 5;                                         -- the top five

-- E2.P: credit transactions in each month
SELECT DATE_FORMAT(txn_date, '%Y-%m') AS month,  -- month as text
  COUNT(*) AS txns,                              -- credits in the month
  SUM(amount_inr) AS credit_inr                  -- rupees in
FROM v_transactions                              -- one row is one transaction
WHERE direction = 'Credit'                       -- money in only
GROUP BY month                                   -- one row per month
ORDER BY month;                                  -- oldest first

-- E3.P: average debit in each account type
SELECT account_type, COUNT(*) AS debits,         -- type and size
  ROUND(AVG(amount_inr)) AS avg_debit            -- rupees per debit
FROM v_transactions                              -- one row is one transaction
WHERE direction = 'Debit'                        -- money out only
GROUP BY account_type                            -- one row per type
ORDER BY avg_debit DESC;                         -- largest first

-- E4.P: the three categories that take the least money
SELECT merchant_category,                        -- the category
  SUM(amount_inr) AS debit_inr                   -- rupees out
FROM v_transactions                              -- one row is one transaction
WHERE direction = 'Debit'                        -- money out only
GROUP BY merchant_category                       -- one row per category
ORDER BY debit_inr                               -- smallest first
LIMIT 3;                                         -- the bottom three

-- E5.P: median and mean credit
WITH d AS (SELECT amount_inr,                            -- credit amounts
    ROW_NUMBER() OVER (ORDER BY amount_inr) AS rn,       -- position in order
    COUNT(*) OVER () AS n                                -- how many credits
  FROM v_transactions                                    -- clean transactions
  WHERE direction = 'Credit')                            -- money in only
SELECT AVG(amount_inr) AS median_inr,                    -- the middle value
  (SELECT ROUND(AVG(amount_inr), 2) FROM d) AS mean_inr  -- the average
FROM d WHERE rn IN ((n + 1) DIV 2, (n + 2) DIV 2);       -- middle row(s)
