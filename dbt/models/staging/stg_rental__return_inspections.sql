select
    inspection_id,
    contract_id,
    vehicle_id,
    inspection_date,
    cast(odometer_km as int64)                as odometer_km,
    missing_parts,                            -- ';'-separated list, NULL = nothing missing
    missing_parts is not null                 as has_missing_parts,
    cast(missing_parts_cost as numeric)       as missing_parts_cost,
    cast(charged_to_customer as numeric)      as charged_to_customer,
    cast(collected_from_customer as numeric)  as collected_from_customer
from {{ source('rental_raw', 'return_inspections') }}
