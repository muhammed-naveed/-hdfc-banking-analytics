-- File: sql/analysis/F_groups.sql
-- Area F: the two groups, A and B. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- F1: customers in each group
SELECT ab_group, COUNT(*) AS customers           -- the two groups
FROM v_customers                                 -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- F2: churn rate in each group
SELECT ab_group, COUNT(*) AS customers,          -- the two groups
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- F3: average total balance in each group
SELECT ab_group,                                 -- the two groups
  ROUND(AVG(total_balance_inr)) AS avg_balance   -- rupees per customer
FROM v_customers                                 -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- F4: share of each group made up of students
SELECT ab_group,                                 -- the two groups
  ROUND(100.0 * AVG(segment = 'Student'), 2)     -- students
    AS student_pct                               -- the share
FROM v_customers                                 -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- F1.P: each group split by gender
SELECT ab_group, gender, COUNT(*) AS customers   -- group, gender, size
FROM v_customers                                 -- one row per customer
GROUP BY ab_group, gender                        -- six pairs
ORDER BY ab_group, gender;                       -- A first

-- F2.P: churn in each group, customers with two accounts only
SELECT ab_group, COUNT(*) AS customers,          -- group and size
  ROUND(100.0 * AVG(is_churned), 2) AS churn_pct -- the rate
FROM v_customers                                 -- one row per customer
WHERE n_accounts = 2                             -- two accounts only
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- F3.P: average tenure in each group
SELECT ab_group, COUNT(*) AS customers,          -- group and size
  ROUND(AVG(tenure_months), 2) AS avg_tenure     -- months with the bank
FROM customer_features                           -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first

-- F4.P: share of each group that is NRI
SELECT ab_group,                                 -- A and B
  SUM(segment = 'NRI') AS nri,                   -- NRI customers
  ROUND(100.0 * SUM(segment = 'NRI')             -- their count times 100
  / COUNT(*), 2) AS pct_nri                      -- over the group size
FROM v_customers                                 -- one row per customer
GROUP BY ab_group                                -- A and B
ORDER BY ab_group;                               -- A first
