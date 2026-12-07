select
    branch_id,
    city,
    cast(fleet_share as float64)           as fleet_share,
    cast(parking_cost_per_unit as numeric) as parking_cost_per_unit,
    cast(building_rent_monthly as numeric) as building_rent_monthly,
    cast(staff_count as int64)             as staff_count,
    cast(avg_salary as numeric)            as avg_salary
from {{ source('rental_raw', 'branches') }}
