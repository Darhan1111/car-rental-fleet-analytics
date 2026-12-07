select
    branch_id,
    opex_month,
    opex_type,                                -- salaries / building_rent / parking_rent / utilities_marketing
    cast(amount as numeric)  as amount
from {{ source('rental_raw', 'corporate_opex') }}
