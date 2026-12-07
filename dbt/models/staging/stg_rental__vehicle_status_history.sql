select
    vehicle_id,
    status              as vehicle_status,
    valid_from,
    valid_to,                                   -- NULL = current status
    valid_to is null    as is_current
from {{ source('rental_raw', 'vehicle_status_history') }}
