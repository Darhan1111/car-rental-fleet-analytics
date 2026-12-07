-- Answers business question #1: which available cars have been idle too long, and what to do.
with v as (
    select * from {{ ref('dim_vehicle') }}
    where current_status = 'available'
),

u12 as (
    select
        vehicle_id,
        safe_divide(sum(days_rented), sum(days_in_fleet)) as utilization_last_12m
    from {{ ref('fct_vehicle_monthly') }}
    where month >= date_sub(date_trunc(date '{{ var("as_of_date") }}', month), interval 11 month)
    group by 1
)

select
    v.vehicle_id,
    v.plate_number,
    v.branch_id,
    v.model_name,
    v.vehicle_class,
    v.vehicle_age_years,
    v.age_band,
    v.current_idle_days,
    v.last_monthly_rate,
    v.reference_monthly_rate,
    u12.utilization_last_12m,
    -- potential revenue lost while idle / potensi revenue hilang selama mengendap
    round(v.reference_monthly_rate / 30 * v.current_idle_days) as lost_revenue_estimate,
    case
        when v.current_idle_days > {{ var('idle_sell_days') }}
             and v.vehicle_age_years >= {{ var('sell_min_age_years') }}
            then '1. Sell / Jual'
        when v.current_idle_days > {{ var('idle_discount_days') }}
            then '2. Discount & push / Diskon & tawarkan'
        when v.current_idle_days > {{ var('idle_alert_days') }}
            then '3. Prioritize / Prioritaskan'
        else '4. Normal'
    end as recommended_action
from v
left join u12 using (vehicle_id)
