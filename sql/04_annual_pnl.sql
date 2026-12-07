-- 04_annual_pnl.sql | Block 9 check: business question #3
SELECT EXTRACT(YEAR FROM month) AS year,
       ROUND(SUM(revenue_billed)/1e9, 1)   AS revenue_bn,
       ROUND(SUM(operating_profit)/1e9, 1) AS operating_profit_bn,
       ROUND(SUM(net_profit)/1e9, 1)       AS net_profit_bn,
       ROUND(SUM(days_rented)/SUM(days_in_fleet), 3) AS utilization
FROM `darhan-portfolio.rental_dev.fct_branch_monthly_pnl`
GROUP BY 1 ORDER BY 1;
