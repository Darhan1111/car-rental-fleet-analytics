# Decisions Log / Catatan Keputusan

| Date | Decision | Why / Alasan |
|---|---|---|
| 2026-12-06 | 100% synthetic data from `ingestion/generate_data.py` (seed 42). | No company data may be used. / Tidak boleh memakai data perusahaan. |
| 2026-12-07 | dbt project & profile named `car_rental` (folder stays `dbt/`). | A project named `dbt` clashes with dbt's internal `dbt` package. |
| 2026-12-07 | Config files written without BOM (`-Encoding ascii`). | PowerShell 5 `utf8` adds a BOM that can break YAML/CSV parsing. |
| 2026-12-07 | Pinned `dbt-core>=1.12,<1.13`. | pip had installed a 1.13 beta; CI needs a stable version. |
| 2026-12-07 | No `dbt snapshot`, no incremental, no `partition_by`; `cluster_by` only. | BigQuery sandbox: no DML, 60-day partition expiry. SCD2 history comes from the generator. |
| 2026-12-07 | Test `return_inspections.contract_id → contracts` set to **warn** (3 rows). | Pawned contracts that ended before Jan 2022 fall outside the window, but the car was recovered & inspected after Jan 2022. Known edge case, kept for transparency. |
| 2026-12-07 | Added `dim_vehicle.reference_monthly_rate` (last rate, else model list-rate midpoint). | 12 available cars were never rented in the window → lost-revenue estimate would be NULL. |
| 2026-12-07 | Utilization always `SUM(days_rented)/SUM(days_in_fleet)`; `missing` days count as in-fleet. | Averaging ratios is wrong at aggregated levels; a pawned car is still a company asset. |
| 2026-12-07 | Revenue recognised by invoice month (accrual), not payment date. | Matches monthly P&L; collections are tracked separately via aging. |
