select
    incident_id,
    contract_id,
    vehicle_id,
    detected_date,
    recovered_date,                           -- NULL = not (yet) recovered
    cast(recovery_cost as numeric)  as recovery_cost,
    cast(is_written_off as bool)    as is_written_off
from {{ source('rental_raw', 'pawn_incidents') }}
