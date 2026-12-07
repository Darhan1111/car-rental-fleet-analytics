# Data Model / Model Data

## ERD
```mermaid
erDiagram
    BRANCHES ||--o{ VEHICLES : owns
    VEHICLE_MODELS ||--o{ VEHICLES : "is model of"
    VEHICLES ||--o{ VEHICLE_STATUS_HISTORY : has
    VEHICLES ||--o{ VEHICLE_COSTS : incurs
    CUSTOMERS ||--o{ CONTRACTS : signs
    VEHICLES ||--o{ CONTRACTS : "rented in"
    CONTRACTS ||--o{ INVOICES : bills
    INVOICES ||--o{ PAYMENTS : "paid by"
    CONTRACTS ||--o| RETURN_INSPECTIONS : "checked at return"
    CONTRACTS ||--o| PAWN_INCIDENTS : "may have"
    BRANCHES ||--o{ CORPORATE_OPEX : incurs
```

## Tables / Tabel
| Table | Grain (1 row = ...) | Key columns |
|---|---|---|
| branches | 1 branch / cabang | branch_id, city, staff_count |
| vehicle_models | 1 car model / model mobil | model_id, rate_min, rate_max |
| vehicles | 1 unit | vehicle_id, model_id, branch_id, purchase_date, sold_date |
| vehicle_status_history | 1 status period (SCD2) | vehicle_id, status, valid_from, valid_to |
| customers | 1 customer / pelanggan | customer_id, employment_type, deposit_months |
| contracts | 1 rental contract / kontrak | contract_id, customer_id, vehicle_id, contract_type, contract_status |
| invoices | 1 monthly invoice / tagihan bulanan | invoice_id, contract_id, due_date, amount |
| payments | 1 payment / pembayaran | payment_id, invoice_id, payment_date, amount |
| return_inspections | 1 return inspection / inspeksi | contract_id, missing_parts_cost |
| pawn_incidents | 1 pawn case / kasus gadai | contract_id, vehicle_id, recovery_cost |
| vehicle_costs | 1 unit x month x cost type | vehicle_id, cost_month, cost_type, amount |
| corporate_opex | 1 branch x month x opex type | branch_id, opex_month, opex_type, amount |
