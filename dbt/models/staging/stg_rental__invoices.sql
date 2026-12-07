select
    invoice_id,
    contract_id,
    invoice_date,
    due_date,
    cast(amount as numeric)       as amount,
    cast(period_month as int64)   as period_month
from {{ source('rental_raw', 'invoices') }}
