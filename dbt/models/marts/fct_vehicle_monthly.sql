{{ config(cluster_by=['branch_id', 'month']) }}

-- Grain: 1 vehicle x 1 month (main dashboard source).
-- Utilization is NOT stored per row: always SUM(days_rented) / SUM(days_in_fleet) at the chosen level.
with days as (
    select
        vehicle_id,
        branch_id,
        model_id,
        date_trunc(calendar_date, month)          as month,
        count(*)                                  as days_in_fleet,
        countif(vehicle_status = 'rented')        as days_rented,
        countif(vehicle_status = 'available')     as days_idle,
        countif(vehicle_status = 'maintenance')   as days_maintenance,
        countif(vehicle_status = 'missing')       as days_missing
    from {{ ref('int_vehicle_days') }}
    group by 1, 2, 3, 4
),

revenue as (
    select
        c.vehicle_id,
        date_trunc(i.invoice_date, month)  as month,
        sum(i.amount)                      as revenue_billed,
        sum(i.amount_paid)                 as revenue_collected_to_date
    from {{ ref('int_invoice_payments') }} i
    join {{ ref('stg_rental__contracts') }} c using (contract_id)
    group by 1, 2
),

costs as (
    select
        vehicle_id,
        cost_month                                  as month,
        sum(amount)                                 as vehicle_opex,
        sum(if(cost_type = 'service',   amount, 0)) as cost_service,
        sum(if(cost_type = 'tire',      amount, 0)) as cost_tire,
        sum(if(cost_type = 'insurance', amount, 0)) as cost_insurance,
        sum(if(cost_type = 'tax_stnk',  amount, 0)) as cost_tax_stnk,
        sum(if(cost_type = 'repair',    amount, 0)) as cost_repair
    from {{ ref('stg_rental__vehicle_costs') }}
    group by 1, 2
),

veh as (
    select vehicle_id, purchase_date, monthly_depreciation, age_band, model_name, vehicle_class
    from {{ ref('dim_vehicle') }}
),

final as (
    select
        {{ dbt_utils.generate_surrogate_key(['d.vehicle_id', 'd.month']) }} as vehicle_month_key,
        d.*,
        veh.model_name,
        veh.vehicle_class,
        round(date_diff(d.month, veh.purchase_date, day) / 365.25, 1)    as vehicle_age_years,
        coalesce(r.revenue_billed, 0)             as revenue_billed,
        coalesce(r.revenue_collected_to_date, 0)  as revenue_collected_to_date,
        coalesce(c.vehicle_opex, 0)               as vehicle_opex,
        coalesce(c.cost_service, 0)               as cost_service,
        coalesce(c.cost_tire, 0)                  as cost_tire,
        coalesce(c.cost_insurance, 0)             as cost_insurance,
        coalesce(c.cost_tax_stnk, 0)              as cost_tax_stnk,
        coalesce(c.cost_repair, 0)                as cost_repair,
        -- pro-rated by days in fleet this month
        veh.monthly_depreciation * d.days_in_fleet / extract(day from last_day(d.month)) as depreciation
    from days d
    left join revenue r using (vehicle_id, month)
    left join costs c   using (vehicle_id, month)
    left join veh       using (vehicle_id)
)

select
    *,
    revenue_billed - vehicle_opex                 as contribution_before_depr,
    revenue_billed - vehicle_opex - depreciation  as contribution_after_depr
from final
