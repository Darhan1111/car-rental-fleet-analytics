-- 02_ar_aging.sql | Block 7 check: AR aging as of 2026-11-30
SELECT aging_bucket, COUNT(*) AS invoices, SUM(amount_outstanding) AS outstanding
FROM `darhan-portfolio.rental_dev.int_invoice_payments`
GROUP BY 1 ORDER BY 1;
