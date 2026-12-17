-- File: sql/analysis/A_customer_base.sql
-- Area A: the customer base. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- A1: customers in each segment, largest first
SELECT segment, COUNT(*) AS customers        -- one row per segment
FROM v_customers                             -- clean customers
GROUP BY segment                             -- five segments
ORDER BY customers DESC;                     -- largest first

-- A2: the five cities with the most customers
SELECT city, COUNT(*) AS customers           -- one row per city
FROM v_customers                             -- clean customers
GROUP BY city                                -- by city
ORDER BY customers DESC                      -- largest first
LIMIT 5;                                     -- the top five

-- A3: average total balance of a customer in each segment
SELECT segment,                                -- the five segments
  ROUND(AVG(total_balance_inr)) AS avg_balance -- rupees per customer
FROM v_customers                               -- total_balance_inr from FIX 2
GROUP BY segment                               -- one row each
ORDER BY avg_balance DESC;                     -- largest first

-- A4: share of customers who hold two accounts
SELECT ROUND(100.0 * SUM(n_accounts = 2)     -- customers with two
  / COUNT(*), 2) AS pct_two_accounts         -- as a percentage
FROM v_customers;                            -- one row per customer

-- A5: accounts of each type and the average balance of each
SELECT account_type, COUNT(*) AS accounts,   -- one row per type
  ROUND(AVG(balance_inr)) AS avg_balance     -- rupees per account
FROM v_accounts                              -- clean accounts
GROUP BY account_type                        -- four types
ORDER BY accounts DESC;                      -- largest first

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- A1.P: customers in each age band, largest first
SELECT age_band, COUNT(*) AS customers       -- one row per age band
FROM v_customers                             -- one row is one customer
GROUP BY age_band                            -- six bands
ORDER BY customers DESC;                     -- largest first

-- A2.P: the three states with the most customers
SELECT state, COUNT(*) AS customers          -- one row per state
FROM v_customers                             -- one row is one customer
GROUP BY state                               -- by state
ORDER BY customers DESC                      -- largest first
LIMIT 3;                                     -- the top three

-- A3.P: average total balance in each income band
SELECT income_band,                            -- the five bands
  ROUND(AVG(total_balance_inr)) AS avg_balance -- rupees per customer
FROM v_customers                               -- total_balance_inr from FIX 2
GROUP BY income_band                           -- one row each
ORDER BY avg_balance DESC;                     -- largest first

-- A4.P: share of customers who are students
SELECT SUM(segment = 'Student') AS students,   -- count of students
  ROUND(100.0 * SUM(segment = 'Student')       -- students times 100
  / COUNT(*), 2) AS pct_students               -- over all customers
FROM v_customers;                              -- one row per customer

-- A5.P: the three branch cities with the most accounts
SELECT branch_city, COUNT(*) AS accounts     -- one row per branch city
FROM v_accounts                              -- one row is one account
GROUP BY branch_city                         -- by branch city
ORDER BY accounts DESC                       -- largest first
LIMIT 3;                                     -- the top three
