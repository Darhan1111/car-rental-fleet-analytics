-- 03_idle_fleet_actions.sql | Block 8 check: business question #1
SELECT recommended_action, COUNT(*) AS cars,
       ROUND(AVG(current_idle_days), 1) AS avg_idle_days,
       SUM(lost_revenue_estimate) AS lost_revenue
FROM `darhan-portfolio.rental_dev.rpt_idle_vehicles`
GROUP BY 1 ORDER BY 1;
