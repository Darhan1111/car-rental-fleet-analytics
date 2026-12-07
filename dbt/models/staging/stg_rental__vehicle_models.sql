select
    model_id,
    model_name,
    brand,
    vehicle_class,
    cast(rate_min as numeric)               as rate_min,
    cast(rate_max as numeric)               as rate_max,
    cast(purchase_price_assumed as numeric) as purchase_price_assumed
from {{ source('rental_raw', 'vehicle_models') }}
