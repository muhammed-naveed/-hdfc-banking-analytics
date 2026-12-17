-- File: sql/analysis/D_holdings.sql
-- Area D: what customers hold. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- D1: customers who hold each product, most held first
SELECT product, COUNT(DISTINCT customer_id) AS customers -- people
FROM v_holdings                                          -- clean holdings
GROUP BY product                                         -- six products
ORDER BY customers DESC;                                 -- most held first

-- D2: average holdings per customer in each segment
SELECT c.segment,                                        -- the five segments
  ROUND(1.0 * COUNT(h.holding_id)                        -- holdings
    / COUNT(DISTINCT c.customer_id), 2) AS per_customer  -- per customer
FROM v_customers c LEFT JOIN v_holdings h                -- keep every customer
  ON h.customer_id = c.customer_id                       -- on the key
GROUP BY c.segment                                       -- one row each
ORDER BY per_customer DESC;                              -- highest first

-- D3: churn rate for each number of holdings
SELECT n_holdings, COUNT(*) AS customers,        -- holdings held
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM customer_features                           -- one row per customer
GROUP BY n_holdings                              -- one row each
ORDER BY n_holdings;                             -- 0 first

-- D4: customers who hold a loan, and the share of them who churned
SELECT has_loan, COUNT(*) AS customers,          -- 0 no loan, 1 loan
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM customer_features                           -- one row per customer
GROUP BY has_loan                                -- two groups
ORDER BY has_loan;                               -- 0 first

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- D1.P: holdings that started in each year
SELECT YEAR(start_date) AS yr,                   -- the year
  COUNT(*) AS holdings                           -- started that year
FROM v_holdings                                  -- one row is one holding
GROUP BY yr                                      -- one row per year
ORDER BY yr;                                     -- oldest first

-- D2.P: average holdings per customer by gender
SELECT gender, COUNT(*) AS customers,            -- group and size
  ROUND(AVG(n_holdings), 2) AS avg_holdings      -- holdings per customer
FROM customer_features                           -- one row per customer
GROUP BY gender                                  -- three values
ORDER BY avg_holdings DESC;                      -- most first

-- D3.P: average total balance for each number of holdings
SELECT n_holdings, COUNT(*) AS customers,        -- holdings held
  ROUND(AVG(total_balance_inr)) AS avg_balance   -- rupees per customer
FROM customer_features                           -- one row per customer
GROUP BY n_holdings                              -- one row each
ORDER BY n_holdings;                             -- 0 first

-- D4.P: customers who hold a credit card, and the share who churned
SELECT COUNT(*) AS card_holders,                 -- customers with a card
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- share who churned
FROM v_customers                                 -- one row per customer
WHERE customer_id IN (SELECT customer_id         -- customers found in
  FROM v_holdings                                -- the holdings table
  WHERE product = 'Credit Card');                -- with a credit card
