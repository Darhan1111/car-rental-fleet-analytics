-- Grain: 1 vehicle (current snapshot as of as_of_date)
with v as (select * from {{ ref('stg_rental__vehicles') }}),
m as (select * from {{ ref('stg_rental__vehicle_models') }}),

cur as (
    select vehicle_id, vehicle_status as current_status, valid_from as current_status_since
    from {{ ref('stg_rental__vehicle_status_history') }}
    where is_current
),

life as (
    select
        vehicle_id,
        count(*)                            as lifetime_fleet_days,
        countif(vehicle_status = 'rented')  as lifetime_rented_days
    from {{ ref('int_vehicle_days') }}
    group by 1
),

last_contract as (
    select vehicle_id, monthly_rate as last_monthly_rate
    from {{ ref('stg_rental__contracts') }}
    qualify row_number() over (partition by vehicle_id order by start_date desc, contract_id desc) = 1
)

select
    v.vehicle_id,
    v.plate_number,
    v.branch_id,
    v.model_id,
    m.model_name,
    m.brand,
    m.vehicle_class,
    v.purchase_date,
    v.purchase_price,
    v.sold_date,
    v.sale_price,
    v.disposal_reason,
    round(date_diff(coalesce(v.sold_date, date '{{ var("as_of_date") }}'), v.purchase_date, day) / 365.25, 1) as vehicle_age_years,
    case
        when date_diff(date '{{ var("as_of_date") }}', v.purchase_date, day) < 365 * 3 then '0-2 yrs'
        when date_diff(date '{{ var("as_of_date") }}', v.purchase_date, day) < 365 * 5 then '3-4 yrs'
        when date_diff(date '{{ var("as_of_date") }}', v.purchase_date, day) < 365 * 6 then '5 yrs'
        else '6+ yrs'
    end                                                                     as age_band,
    cur.current_status,
    cur.current_status_since,
    case when cur.current_status = 'available'
         then date_diff(date '{{ var("as_of_date") }}', cur.current_status_since, day) end as current_idle_days,
    safe_divide(life.lifetime_rented_days, life.lifetime_fleet_days)        as lifetime_utilization,
    lc.last_monthly_rate,
    -- fallback for units never rented in the window: midpoint of the model's list rate
    coalesce(lc.last_monthly_rate, (m.rate_min + m.rate_max) / 2)           as reference_monthly_rate,
    {{ monthly_depreciation('v.purchase_price') }}                          as monthly_depreciation
from v
left join m using (model_id)
left join cur using (vehicle_id)
left join life using (vehicle_id)
left join last_contract lc using (vehicle_id)
