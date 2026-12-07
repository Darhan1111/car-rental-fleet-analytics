-- Grain: 1 invoice, with payment status, lateness and aging bucket as of as_of_date
with invoices as (
    select * from {{ ref('stg_rental__invoices') }}
),

payments as (
    select
        invoice_id,
        sum(amount)        as amount_paid,
        max(payment_date)  as last_payment_date
    from {{ ref('stg_rental__payments') }}
    group by 1
),

joined as (
    select
        i.*,
        coalesce(p.amount_paid, 0)              as amount_paid,
        i.amount - coalesce(p.amount_paid, 0)   as amount_outstanding,
        p.last_payment_date,
        coalesce(p.amount_paid, 0) >= i.amount  as is_fully_paid
    from invoices i
    left join payments p using (invoice_id)
),

with_days as (
    select
        *,
        case when is_fully_paid
             then date_diff(last_payment_date, due_date, day) end                  as days_late_at_payment,
        case when not is_fully_paid
             then date_diff(date '{{ var("as_of_date") }}', due_date, day) end     as days_past_due
    from joined
)

select
    *,
    {{ aging_bucket('days_past_due') }}                          as aging_bucket,
    coalesce(is_fully_paid and days_late_at_payment > 0, false)  as is_paid_late
from with_days
