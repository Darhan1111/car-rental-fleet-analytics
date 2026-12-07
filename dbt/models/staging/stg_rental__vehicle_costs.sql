select
    vehicle_id,
    cost_month,
    cost_type,                                -- service / tire / insurance / tax_stnk / repair
    cast(amount as numeric)  as amount
from {{ source('rental_raw', 'vehicle_costs') }}
