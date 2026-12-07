select
    payment_id,
    invoice_id,
    payment_date,
    cast(amount as numeric)  as amount,
    payment_method
from {{ source('rental_raw', 'payments') }}
