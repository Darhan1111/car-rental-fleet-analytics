-- Grain: 1 contract, enriched with customer, vehicle, billing, loss and the ML label
with contracts as (select * from {{ ref('stg_rental__contracts') }}),
customers as (select * from {{ ref('stg_rental__customers') }}),
vehicles  as (select * from {{ ref('stg_rental__vehicles') }}),
models    as (select * from {{ ref('stg_rental__vehicle_models') }}),

inv as (
    select
        contract_id,
        count(*)                   as invoices_issued,
        sum(amount)                as amount_billed,
        sum(amount_paid)           as amount_collected,
        sum(amount_outstanding)    as amount_outstanding,
        countif(is_paid_late)      as invoices_paid_late,
        max(greatest(coalesce(days_late_at_payment, 0), coalesce(days_past_due, 0))) as max_days_late
    from {{ ref('int_invoice_payments') }}
    group by 1
),

insp as (
    select
        contract_id,
        sum(missing_parts_cost)                            as missing_parts_cost,
        sum(missing_parts_cost - collected_from_customer)  as missing_parts_loss
    from {{ ref('stg_rental__return_inspections') }}
    group by 1
),

pawn as (
    select
        contract_id,
        sum(coalesce(recovery_cost, 0))  as pawn_recovery_cost,
        logical_or(is_written_off)       as is_pawn_written_off
    from {{ ref('stg_rental__pawn_incidents') }}
    group by 1
)

select
    c.*,
    cu.employment_type,
    cu.deposit_months,
    cu.customer_age,
    cu.signup_channel,
    row_number() over (partition by c.customer_id order by c.start_date, c.contract_id) > 1  as is_repeat_customer,
    m.model_name,
    m.vehicle_class,
    round(date_diff(c.start_date, v.purchase_date, day) / 365.25, 1)  as vehicle_age_years,
    coalesce(i.invoices_issued, 0)       as invoices_issued,
    coalesce(i.amount_billed, 0)         as amount_billed,
    coalesce(i.amount_collected, 0)      as amount_collected,
    coalesce(i.amount_outstanding, 0)    as amount_outstanding,
    coalesce(i.invoices_paid_late, 0)    as invoices_paid_late,
    coalesce(i.max_days_late, 0)         as max_days_late,
    coalesce(s.missing_parts_cost, 0)    as missing_parts_cost,
    coalesce(s.missing_parts_loss, 0)    as missing_parts_loss,
    coalesce(p.pawn_recovery_cost, 0)    as pawn_recovery_cost,
    coalesce(p.is_pawn_written_off, false) as is_pawn_written_off,
    -- ML label: "bad" contract = defaulted, pawned, or any invoice > 60 days late
    c.contract_status in ('defaulted', 'pawned') or coalesce(i.max_days_late, 0) > 60  as is_bad_contract
from contracts c
left join customers cu using (customer_id)
left join vehicles v   using (vehicle_id)
left join models m     on v.model_id = m.model_id
left join inv i        using (contract_id)
left join insp s       using (contract_id)
left join pawn p       using (contract_id)
