select
    customer_id,
    signup_date,
    employment_type,                            -- karyawan / wiraswasta / freelancer
    cast(deposit_months as int64)  as deposit_months,
    signup_channel,
    cast(age as int64)             as customer_age
from {{ source('rental_raw', 'customers') }}
