-- 1. Top 5 funds by AUM
SELECT d.scheme_name, p.aum_crore FROM fact_performance p
JOIN dim_fund d USING (amfi_code) ORDER BY p.aum_crore DESC LIMIT 5;

-- 2. Average NAV per month for each fund
SELECT amfi_code, substr(date,1,7) AS month, ROUND(AVG(nav),2) AS avg_nav
FROM fact_nav GROUP BY amfi_code, month ORDER BY amfi_code, month;

-- 3. SIP year-on-year growth
WITH y AS (SELECT substr(month,1,4) AS year, SUM(sip_inflow_crore) AS total
           FROM sip_monthly GROUP BY year)
SELECT year, total,
       ROUND(100.0*(total - LAG(total) OVER (ORDER BY year)) / LAG(total) OVER (ORDER BY year), 2) AS yoy_growth_pct
FROM y;

-- 4. Transactions by state
SELECT state, COUNT(*) AS transactions, SUM(amount_inr) AS total_amount
FROM fact_transactions GROUP BY state ORDER BY total_amount DESC;

-- 5. Funds with expense ratio below 1%
SELECT d.scheme_name, p.expense_ratio_pct FROM fact_performance p
JOIN dim_fund d USING (amfi_code) WHERE p.expense_ratio_pct < 1 ORDER BY p.expense_ratio_pct;

-- 6. Amount by transaction type
SELECT transaction_type, COUNT(*) AS transactions, SUM(amount_inr) AS total_amount
FROM fact_transactions GROUP BY transaction_type;

-- 7. Top 5 funds by 3-year return
SELECT d.scheme_name, p.return_3yr_pct, p.alpha FROM fact_performance p
JOIN dim_fund d USING (amfi_code) ORDER BY p.return_3yr_pct DESC LIMIT 5;

-- 8. Total net inflow by category
SELECT category, SUM(net_inflow_crore) AS total_inflow_crore
FROM category_inflows GROUP BY category ORDER BY total_inflow_crore DESC;

-- 9. Latest AUM by fund house
SELECT fund_house, aum_crore FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum) ORDER BY aum_crore DESC;

-- 10. Top sectors by holding value
SELECT sector, ROUND(SUM(market_value_cr),2) AS value_cr
FROM portfolio_holdings GROUP BY sector ORDER BY value_cr DESC;
