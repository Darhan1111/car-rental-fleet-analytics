select
    contract_id,
    customer_id,
    vehicle_id,
    branch_id,
    booking_channel,
    contract_type,
    cast(contract_months as int64)   as contract_months,
    cast(monthly_rate as numeric)    as monthly_rate,
    cast(deposit_amount as numeric)  as deposit_amount,
    start_date,
    planned_end_date,
    actual_end_date,                            -- NULL = still active
    contract_status
from {{ source('rental_raw', 'contracts') }}
