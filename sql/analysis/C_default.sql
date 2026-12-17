-- File: sql/analysis/C_default.sql
-- Area C: who defaults. One query for each requirement.
USE hdfc_work;                               -- the clean views live here

-- C1: overall default rate on loans
SELECT SUM(default_flag) AS defaults,                -- loans in default
  COUNT(*) AS loans,                                 -- all loans
  ROUND(100.0 * AVG(default_flag), 2) AS default_pct -- the rate
FROM v_loans;                                        -- one row per loan

-- C2: default rate for each loan type
SELECT loan_type, COUNT(*) AS loans,                 -- the five types
  ROUND(100.0 * AVG(default_flag), 2) AS default_pct -- the rate
FROM v_loans                                         -- one row per loan
GROUP BY loan_type                                   -- one row each
ORDER BY default_pct DESC;                           -- highest first

-- C3: default rate by the borrower's income band
SELECT c.income_band, COUNT(*) AS loans,               -- the five bands
  ROUND(100.0 * AVG(l.default_flag), 2) AS default_pct -- the rate
FROM v_loans l JOIN v_customers c                      -- loan and borrower
  ON c.customer_id = l.customer_id                     -- on the key
GROUP BY c.income_band                                 -- one row each
ORDER BY default_pct DESC;                             -- highest first

-- C4: default rate for each count of late payments
SELECT delinquency_count, COUNT(*) AS loans,         -- late payments
  ROUND(100.0 * AVG(default_flag), 2) AS default_pct -- the rate
FROM v_loans                                         -- one row per loan
GROUP BY delinquency_count                           -- one row each
ORDER BY delinquency_count;                          -- 0 first

-- C5: average interest rate, loans in default against not in default
SELECT default_flag, COUNT(*) AS loans,              -- 0 repaid, 1 default
  ROUND(AVG(interest_rate), 2) AS avg_rate           -- the average rate
FROM v_loans                                         -- one row per loan
GROUP BY default_flag                                -- two groups
ORDER BY default_flag;                               -- 0 first

-- C6: default rate with and without the loans flagged after_churn
SELECT after_churn, COUNT(*) AS loans,               -- 0 normal, 1 flagged
  ROUND(100.0 * AVG(default_flag), 2) AS default_pct -- the rate
FROM v_loans                                         -- one row per loan
GROUP BY after_churn                                 -- two groups
ORDER BY after_churn;                                -- 0 first

-- ---------------------------------------------------------------
-- Practice: the same questions, a different slice
-- ---------------------------------------------------------------

-- C1.P: number of loans and the average loan size
SELECT COUNT(*) AS loans,                            -- all loans
  ROUND(AVG(principal_inr)) AS avg_principal         -- rupees per loan
FROM v_loans;                                        -- one row is one loan

-- C2.P: average interest rate for each loan type
SELECT loan_type,                                    -- five types
  ROUND(AVG(interest_rate), 2) AS avg_rate           -- percent per year
FROM v_loans                                         -- one row is one loan
GROUP BY loan_type                                   -- one row each
ORDER BY avg_rate DESC;                              -- highest first

-- C3.P: default rate by customer segment
SELECT c.segment, COUNT(*) AS loans,                 -- segment and loan count
  ROUND(100.0 * AVG(l.default_flag), 2) AS dflt      -- default rate
FROM v_loans l                                       -- one row is one loan
JOIN v_customers c                                   -- bring in the segment
  ON c.customer_id = l.customer_id                   -- shared key
GROUP BY c.segment                                   -- one row per segment
ORDER BY dflt DESC;                                  -- highest first

-- C4.P: default rate by loan size band
SELECT CASE WHEN principal_inr < 500000 THEN 'Small' -- under 5 lakh
  WHEN principal_inr <= 1500000 THEN 'Medium'        -- up to 15 lakh
  ELSE 'Large' END AS size_band,                     -- above that
  COUNT(*) AS loans,                                 -- loans in the band
  ROUND(100.0 * AVG(default_flag), 2) AS dflt        -- default rate
FROM v_loans                                         -- one row is one loan
GROUP BY size_band                                   -- three bands
ORDER BY dflt DESC;                                  -- highest first

-- C5.P: average loan size, loans in default against not in default
SELECT default_flag, COUNT(*) AS loans,              -- 1 is in default
  ROUND(AVG(principal_inr)) AS avg_principal         -- rupees per loan
FROM v_loans                                         -- one row is one loan
GROUP BY default_flag                                -- two groups
ORDER BY default_flag;                               -- 0 first

-- C6.P: average EMI, all loans and with after-churn loans left out
SELECT ROUND(AVG(emi_inr)) AS all_loans,             -- every loan
  ROUND(AVG(CASE WHEN after_churn = 0                -- only if not after churn
    THEN emi_inr END)) AS without_after_churn        -- NULL rows are skipped
FROM v_loans;                                        -- one row is one loan
