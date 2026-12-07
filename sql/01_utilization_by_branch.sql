-- 01_utilization_by_branch.sql | Block 6 check
-- Utilization = rented days / days in fleet (never AVG of ratios)
SELECT branch_id,
       COUNT(*) AS vehicle_days,
       ROUND(COUNTIF(vehicle_status = 'rented') / COUNT(*), 3) AS utilization
FROM `darhan-portfolio.rental_dev.int_vehicle_days`
GROUP BY 1 ORDER BY utilization DESC;
