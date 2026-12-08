# Dashboard QA checklist

Report: https://lookerstudio.google.com/reporting/c3c938b8-8b14-4d1b-a46a-8a5694b3e731
Checked on: 2026-12-08 Â· Data: rental_dev (synthetic), refreshed by GitHub Actions

## 1. Number reconciliation (dashboard vs direct SQL)

| #   | Metric                                    | Dashboard setting                     | Dashboard value | SQL value       | Diff |
| --- | ----------------------------------------- | ------------------------------------- | --------------- | --------------- | ---- |
| 1   | National utilization, Dec 2025 â€“ Nov 2026 | Page 1, date Dec 1 2025 â€“ Nov 30 2026 | 83.9%           | 0.83902 (83.9%) | 0 âœ… |
| 2   | Revenue 2026 (Jan â€“ Nov)                  | Page 1, date Jan 1 â€“ Nov 30 2026      | Rp147.1B        | 147,112,500,000 | 0 âœ… |
| 3   | Net profit 2026 (Jan â€“ Nov)               | Page 1, date Jan 1 â€“ Nov 30 2026      | Rp33.7B         | 33,680,258,723  | 0 âœ… |
| 4   | Outstanding AR (snapshot)                 | Page 4 scorecard                      | Rp13.27B        | 13,272,156,674  | 0 âœ… |
| 5   | Vehicles idle > 60 days                   | Page 2 scorecard                      | 49              | 49              | 0 âœ… |

Dashboard values are shown rounded (compact numbers); they match the SQL values at the displayed precision.

SQL used: see the project guide, Block 17 (queries against `rental_dev.fct_vehicle_monthly`, `fct_branch_monthly_pnl`, `fct_invoices`, `rpt_idle_vehicles`).

## 2. Polish checklist

- [x] Every chart title states an insight, not a metric name
- [x] Consistent Rupiah format (Rp + abbreviations)
- [x] No "null" labels, truncated axes or unnecessary legends
- [x] Period & branch filters are report-level (synced across pages)
- [x] Page navigation + footer on all 5 pages
- [x] Tested in incognito (public access) and on a small screen
- [x] Shared as "Anyone with the link can view"; URL added to `dbt/models/exposures.yml`
- [x] Screenshots `images/dashboard_p1.png` â€¦ `p5.png` (demo GIF skipped)

## 3. Known limitations

- Snapshot charts (AR, aging, high-risk watchlist, idle list) ignore the date filter by design.
- Page 5 contract & car-age charts use full history (not the date filter) to keep sample sizes meaningful.
- The waterfall's last bar is labelled "Total" (= net profit); Looker Studio cannot rename it.
