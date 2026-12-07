-- Grain: 1 branch x 1 month. Answers business question #3 (monthly P&L).
with fleet as (
    select
        branch_id,
        month,
        count(distinct vehicle_id)       as fleet_units,
        sum(days_in_fleet)               as days_in_fleet,
        sum(days_rented)                 as days_rented,
        sum(days_idle)                   as days_idle,
        sum(days_maintenance)            as days_maintenance,
        sum(days_missing)                as days_missing,
        sum(revenue_billed)              as revenue_billed,
        sum(revenue_collected_to_date)   as revenue_collected_to_date,
        sum(vehicle_opex)                as vehicle_opex,
        sum(depreciation)                as depreciation
    from {{ ref('fct_vehicle_monthly') }}
    group by 1, 2
),

corp as (
    select
        branch_id,
        opex_month                                              as month,
        sum(amount)                                             as corporate_opex,
        sum(if(opex_type = 'salaries', amount, 0))              as opex_salaries,
        sum(if(opex_type = 'building_rent', amount, 0))         as opex_building_rent,
        sum(if(opex_type = 'parking_rent', amount, 0))          as opex_parking_rent,
        sum(if(opex_type = 'utilities_marketing', amount, 0))   as opex_utilities_marketing
    from {{ ref('stg_rental__corporate_opex') }}
    group by 1, 2
),

parts as (
    select
        c.branch_id,
        date_trunc(r.inspection_date, month)                    as month,
        sum(r.missing_parts_cost - r.collected_from_customer)   as loss_missing_parts
    from {{ ref('stg_rental__return_inspections') }} r
    join {{ ref('stg_rental__contracts') }} c using (contract_id)
    group by 1, 2
),

pawn as (
    select
        c.branch_id,
        date_trunc(p.detected_date, month)   as month,
        sum(coalesce(p.recovery_cost, 0))    as loss_pawn_recovery
    from {{ ref('stg_rental__pawn_incidents') }} p
    join {{ ref('stg_rental__contracts') }} c using (contract_id)
    group by 1, 2
)

select
    {{ dbt_utils.generate_surrogate_key(['f.branch_id', 'f.month']) }} as branch_month_key,
    f.*,
    b.city,
    g.region,
    g.latitude,
    g.longitude,
    coalesce(corp.corporate_opex, 0)            as corporate_opex,
    coalesce(corp.opex_salaries, 0)             as opex_salaries,
    coalesce(corp.opex_building_rent, 0)        as opex_building_rent,
    coalesce(corp.opex_parking_rent, 0)         as opex_parking_rent,
    coalesce(corp.opex_utilities_marketing, 0)  as opex_utilities_marketing,
    coalesce(parts.loss_missing_parts, 0)       as loss_missing_parts,
    coalesce(pawn.loss_pawn_recovery, 0)        as loss_pawn_recovery,
    f.revenue_billed - f.vehicle_opex - coalesce(corp.corporate_opex, 0)              as operating_profit,
    f.revenue_billed - f.vehicle_opex - coalesce(corp.corporate_opex, 0) - f.depreciation
        - coalesce(parts.loss_missing_parts, 0) - coalesce(pawn.loss_pawn_recovery, 0) as net_profit
from fleet f
left join corp  using (branch_id, month)
left join parts using (branch_id, month)
left join pawn  using (branch_id, month)
left join {{ ref('stg_rental__branches') }} b using (branch_id)
left join {{ ref('branch_geo') }} g using (branch_id)
