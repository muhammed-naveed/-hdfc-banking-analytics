-- File: sql/analysis/B_churn.sql
-- Area B: who leaves. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- B1: overall churn rate and number of customers who churned
SELECT SUM(is_churned) AS churned,               -- customers who left
  COUNT(*) AS customers,                         -- all customers
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers;                                -- one row per customer

-- B2: churn rate in each segment, highest first
SELECT segment, COUNT(*) AS customers,           -- the five segments
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY segment                                 -- one row each
ORDER BY churn_pct DESC;                         -- highest first

-- B3: churn rate in each income band, highest first
SELECT income_band, COUNT(*) AS customers,       -- the five bands
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY income_band                             -- one row each
ORDER BY churn_pct DESC;                         -- highest first

-- B4: churn rate in each age band
SELECT age_band, COUNT(*) AS customers,          -- the age brackets
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY age_band                                -- one row each
ORDER BY churn_pct DESC;                         -- highest first

-- B5: churn for customers with one account against two accounts
SELECT n_accounts, COUNT(*) AS customers,        -- one or two accounts
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY n_accounts                              -- two groups
ORDER BY n_accounts;                             -- one, then two

-- B6: customers who churned in each month
SELECT DATE_FORMAT(churn_date, '%Y-%m') AS month, -- year and month
  COUNT(*) AS churned                             -- customers who left
FROM v_customers                                  -- one row per customer
WHERE is_churned = 1                              -- only those who left
GROUP BY month                                    -- one row per month
ORDER BY month;                                   -- oldest first

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- B1.P: churn among female customers
SELECT COUNT(*) AS customers,                    -- female customers
  SUM(is_churned) AS churned,                    -- of them, churned
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
WHERE gender = 'Female';                         -- only female customers

-- B2.P: churn rate for each gender
SELECT gender, COUNT(*) AS customers,            -- group and size
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY gender                                  -- three values
ORDER BY churn_pct DESC;                         -- highest first

-- B3.P: three cities with the highest churn rate (800+ customers)
SELECT city, COUNT(*) AS customers,              -- city and size
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY city                                    -- by city
HAVING COUNT(*) >= 800                           -- big enough cities only
ORDER BY churn_pct DESC                          -- highest first
LIMIT 3;                                         -- the top three

-- B4.P: churn by age band, students only
SELECT age_band, COUNT(*) AS students,           -- band and size
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
WHERE segment = 'Student'                        -- students only
GROUP BY age_band                                -- one row per band
ORDER BY age_band;                               -- youngest first

-- B5.P: churn for customers with and without a loan
SELECT has_loan, COUNT(*) AS customers,          -- 1 holds a loan
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM customer_features                           -- one row per customer
GROUP BY has_loan                                -- two groups
ORDER BY has_loan;                               -- 0 first

-- B6.P: customers who joined in each year
SELECT YEAR(join_date) AS yr,                    -- the year
  COUNT(*) AS customers                          -- joined that year
FROM v_customers                                 -- one row per customer
GROUP BY yr                                      -- one row per year
ORDER BY yr;                                     -- oldest first
