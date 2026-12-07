# Metric Definitions / Definisi Metrik

> **EN:** Single source of truth for every KPI in the dbt marts, notebook and dashboard. All ratios are computed as **SUM / SUM at the chosen level** — never the average of row-level ratios.
>
> **ID:** Definisi tunggal semua KPI di mart dbt, notebook, dan dashboard. Semua rasio dihitung **SUM / SUM pada level agregasi yang dipilih** — tidak pernah rata-rata dari rasio per baris.

As-of date / tanggal acuan: **2026-11-30**. Reporting window / periode: **Jan 2022 – Nov 2026**. Currency / mata uang: IDR.

## 1. Fleet / Armada
| Metric | Formula | Source model | Notes / Catatan | Reference value* |
|---|---|---|---|---|
| Fleet units | `COUNT(DISTINCT vehicle_id)` where `days_in_fleet > 0` | `fct_vehicle_monthly` | Sold & written-off cars leave the fleet. / Mobil terjual & dihapusbukukan keluar dari armada. | 1,822 active (Nov 2026) |
| **Utilization** | `SUM(days_rented) / SUM(days_in_fleet)` | `fct_vehicle_monthly`, `fct_branch_monthly_pnl` | `missing` (pawned) cars stay in the fleet → they lower utilization. / Mobil `missing` (digadai) tetap dihitung di armada → menurunkan utilisasi. | 84.4% overall; BDG 87.1% → MKS 78.6% |
| Idle share | `SUM(days_idle) / SUM(days_in_fleet)` | same | | |
| Idle days | `as_of_date − current_status_since`, only for status `available` | `dim_vehicle`, `rpt_idle_vehicles` | | 6+ yrs: 72 days vs 0–2 yrs: 17 days |
| Recommended action | Sell if idle > 60 days and age ≥ 5 yrs; Discount if idle > 30; Prioritize if idle > 14; else Normal | `rpt_idle_vehicles` | Thresholds are dbt vars (`idle_*_days`, `sell_min_age_years`). | Sell 44 · Discount 49 · Prioritize 56 · Normal 95 |
| Lost revenue estimate | `reference_monthly_rate / 30 × current_idle_days` | `rpt_idle_vehicles` | `reference_monthly_rate` = last contract rate, or model list-rate midpoint if never rented. | Rp 3.63B (Sell: Rp 2.25B) |

## 2. Revenue & profit / Pendapatan & laba
| Metric | Formula | Source model | Notes / Catatan | Reference value* |
|---|---|---|---|---|
| Revenue | `SUM(revenue_billed)` = invoiced amount by invoice month (accrual) | `fct_branch_monthly_pnl` | Reconciles 1:1 with `stg_rental__invoices` (test `assert_revenue_reconciles`). | Rp 162.2B (2025) |
| Revenue per unit (RPU) | `SUM(revenue_billed) / SUM(fleet_units)` per month | `fct_branch_monthly_pnl` | | |
| Vehicle opex | service + tire + insurance + tax/STNK + repair | `fct_vehicle_monthly` | | Rp 36.5B (2025) |
| Corporate opex | salaries + building rent + parking + utilities/marketing | `fct_branch_monthly_pnl` | | Rp 27.8B (2025) |
| Depreciation | `purchase_price × (1 − 35%) / 84 months`, pro-rated by days in fleet | `fct_vehicle_monthly` | Straight-line, 7-yr life, 35% residual (dbt vars). / Garis lurus, umur 7 th, nilai sisa 35%. | |
| **Operating profit** | revenue − vehicle opex − corporate opex | `fct_branch_monthly_pnl` | | Rp 97.9B (2025), margin ≈ 60% |
| **Net profit** | operating profit − depreciation − losses | `fct_branch_monthly_pnl` | Losses = uncollected missing parts + pawn recovery cost. | Rp 39.7B (2025), margin ≈ 24% |
| Operating / net margin | `SUM(profit) / SUM(revenue_billed)` | | | |

## 3. Collections / Penagihan
| Metric | Formula | Source model | Notes / Catatan | Reference value* |
|---|---|---|---|---|
| Collection rate | `SUM(amount_paid) / SUM(amount)` for invoices with `due_date ≤ as_of_date` | `fct_invoices` | Not-yet-due invoices are excluded. / Tagihan yang belum jatuh tempo tidak dihitung. | 98.5% |
| Outstanding (AR) | `SUM(amount_outstanding)` | `fct_invoices` | | Rp 13.27B |
| Aging bucket | days past due: Current · 1–30 · 31–60 · 61–90 · >90 | `fct_invoices` (macro `aging_bucket`) | Number prefix keeps the sort order in BI. | >90 days = Rp 9.07B (68% of AR) |
| Late invoice rate | invoices paid late or still past due / all invoices | `fct_invoices` | | Freelancer 39% vs employee 20% |

## 4. Risk & loss / Risiko & kerugian
| Metric | Formula | Source model | Notes / Catatan | Reference value* |
|---|---|---|---|---|
| **Bad contract** (ML label) | `contract_status IN ('defaulted','pawned') OR max_days_late > 60` | `fct_contracts` | Label known only after the fact; the ML model predicts it at signing. | 7.8% of contracts |
| Bad contract rate | `COUNTIF(is_bad_contract) / COUNT(contract_id)` | `fct_contracts` | | |
| Missing-parts loss | `SUM(missing_parts_cost − collected_from_customer)` | `fct_branch_monthly_pnl` | | Rp 1.37B (2022–2026) |
| Pawn recovery cost | `SUM(recovery_cost)` | `fct_branch_monthly_pnl` | 13 cars never recovered → written off. | Rp 1.68B (2022–2026) |
| Total loss | missing-parts loss + pawn recovery cost | | | Rp 3.05B |

\* Reference values from the synthetic data (seed 42, 2,500 units) as of 2026-11-30; they change if the generator config changes. / Nilai acuan dari data sintetis (seed 42), berubah jika konfigurasi generator diubah.
