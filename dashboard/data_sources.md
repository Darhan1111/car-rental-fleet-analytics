# Looker Studio — Data Sources & Calculated Fields

Connector: **BigQuery → My projects → `darhan-portfolio` → `rental_dev` → table**.
For every data source: **Data credentials = Owner's credentials** (so public viewers can see data) and **Data freshness = 12 hours**.

> Rule: every ratio is `SUM(...) / SUM(...)` (or `/ COUNT(...)`) — never `AVG` of a ratio.
> As-of date of the synthetic data is fixed at **2026-11-30**, so "due" logic uses `DATE(2026, 11, 30)`.
> Never connect `int_vehicle_days` (~3M rows) — use the monthly marts.

## DS1 · `fct_branch_monthly_pnl` — pages 1, 3, 4, 5
Field setup: `month` → type **Date (Year Month)**; `branch_id`, `city`, `region` → Text.

| Calculated field | Formula | Format |
|---|---|---|
| Utilization | `SUM(days_rented) / SUM(days_in_fleet)` | Percent |
| Idle share | `SUM(days_idle) / SUM(days_in_fleet)` | Percent |
| Maintenance share | `SUM(days_maintenance) / SUM(days_in_fleet)` | Percent |
| Avg active fleet | `SUM(fleet_units) / COUNT_DISTINCT(month)` | Number, 0 dec |
| Revenue per unit-month | `SUM(revenue_billed) / SUM(fleet_units)` | Currency (Rp), compact |
| Operating margin | `SUM(operating_profit) / SUM(revenue_billed)` | Percent |
| Net margin | `SUM(net_profit) / SUM(revenue_billed)` | Percent |
| Total loss | `SUM(loss_missing_parts) + SUM(loss_pawn_recovery)` | Currency (Rp), compact |
| Branch location | `CONCAT(CAST(latitude AS TEXT), ",", CAST(longitude AS TEXT))` | Type: **Geo → Latitude, Longitude** |

## DS2 · `fct_vehicle_monthly` — pages 2, 3, 5
`month` → Date (Year Month).

| Calculated field | Formula | Format |
|---|---|---|
| Utilization | `SUM(days_rented) / SUM(days_in_fleet)` | Percent |
| Age year | `FLOOR(vehicle_age_years)` | Number (use as dimension) |
| Contribution per unit-month | `SUM(contribution_after_depr) / COUNT(vehicle_month_key)` | Currency (Rp), compact |
| Revenue per unit-month | `SUM(revenue_billed) / COUNT(vehicle_month_key)` | Currency (Rp), compact |
| Opex per unit-month | `SUM(vehicle_opex) / COUNT(vehicle_month_key)` | Currency (Rp), compact |

## DS3 · `rpt_idle_vehicles` — page 2
| Calculated field | Formula | Format |
|---|---|---|
| Cars available | `COUNT(vehicle_id)` | Number |
| Idle > 30 days | `SUM(CASE WHEN current_idle_days > 30 THEN 1 ELSE 0 END)` | Number |
| Idle > 60 days | `SUM(CASE WHEN current_idle_days > 60 THEN 1 ELSE 0 END)` | Number |
| Action (short) | `TRIM(REGEXP_EXTRACT(recommended_action, "^[0-9]. ([^/]+)"))` | Text |

## DS4 · `fct_invoices` — pages 1, 4
`invoice_month` → Date (Year Month).

| Calculated field | Formula | Format |
|---|---|---|
| Due flag | `CASE WHEN due_date <= DATE(2026, 11, 30) THEN 1 ELSE 0 END` | Number |
| Late flag | `CASE WHEN is_paid_late = TRUE OR IFNULL(days_past_due, 0) > 0 THEN 1 ELSE 0 END` | Number |
| Late invoice rate | `SUM(Late flag) / SUM(Due flag)` | Percent |
| Collection rate | `SUM(CASE WHEN due_date <= DATE(2026, 11, 30) THEN amount_paid ELSE 0 END) / SUM(CASE WHEN due_date <= DATE(2026, 11, 30) THEN amount ELSE 0 END)` | Percent |
| % AR > 60 days | `SUM(CASE WHEN aging_bucket IN ("3. 61-90 days", "4. >90 days") THEN amount_outstanding ELSE 0 END) / SUM(amount_outstanding)` | Percent |
| Deposit label | `CONCAT(CAST(deposit_months AS TEXT), " mo deposit")` | Text |

## DS5 · `fct_contracts` — page 5 (Q7)
Add a data-source filter: `contract_status` **does not equal** `active` (closed contracts only).

| Calculated field | Formula | Format |
|---|---|---|
| Bad contract rate | `SUM(CASE WHEN is_bad_contract = TRUE THEN 1 ELSE 0 END) / COUNT(contract_id)` | Percent |
| Revenue per contract-month | `SUM(amount_billed) / SUM(invoices_issued)` | Currency (Rp), compact |
| Net cash per contract-month | `(SUM(amount_collected) - SUM(missing_parts_loss) - SUM(pawn_recovery_cost)) / SUM(invoices_issued)` | Currency (Rp), compact |

## DS6 · `rpt_contract_risk` — page 4
| Calculated field | Formula | Format |
|---|---|---|
| High-risk contracts | `SUM(CASE WHEN risk_band = "High" THEN 1 ELSE 0 END)` | Number |
| Band order | `CASE risk_band WHEN "High" THEN 1 WHEN "Medium" THEN 2 ELSE 3 END` | Number (sort only) |

## DS7 · `rpt_pnl_long` — page 5 (P&L table & waterfall)
Long format of `fct_branch_monthly_pnl`: 7 rows per branch-month (`line_order` 1–7). Costs are stored as negative numbers, so `SUM(amount)` over the non-subtotal lines = net profit (tested by `assert_pnl_long_reconciles`).

| Field / setting | Value |
|---|---|
| Pivot table | Row `line_item` (sort ascending), column `month` (Year Month), metric `SUM(amount)`, compact numbers |
| Waterfall | Dimension `line_item`, metric `SUM(amount)`, chart filter `is_subtotal = false`, total "At end" (= net profit) |
| Date range dimension | `month` |

## Reference values to check after connecting (should match exactly)
| Check | Data source | Expected |
|---|---|---|
| Revenue 2025 | DS1, date range 2025 | Rp 162.2B |
| Net profit 2025 | DS1 | Rp 39.7B |
| Utilization, Dec 2025 – Nov 2026 | DS1 | 83.9% |
| Outstanding AR | DS4, no date filter | Rp 13.3B |
| Idle > 60 days | DS3 | 49 cars |
| High-risk contracts | DS6 | 244 |
| Active fleet, Nov 2026 | DS1, date range Nov 2026 | 1,839 units |
| Revenue 2026 (Jan – Nov) | DS1, date Jan 1 – Nov 30 2026 | Rp147.1B (147,112,500,000) |
| Net profit 2026 (Jan – Nov) | DS1, date Jan 1 – Nov 30 2026 | Rp33.7B (33,680,258,723) |
