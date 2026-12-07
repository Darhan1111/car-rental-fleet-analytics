select
    vehicle_id,
    plate_number,
    model_id,
    branch_id,
    cast(manufacture_year as int64)  as manufacture_year,
    purchase_date,
    cast(purchase_price as numeric)  as purchase_price,
    sold_date,                                  -- NULL = still in fleet
    cast(sale_price as numeric)      as sale_price,
    disposal_reason                             -- end_of_life / written_off
from {{ source('rental_raw', 'vehicles') }}
