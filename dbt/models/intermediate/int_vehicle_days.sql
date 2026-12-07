{{ config(materialized='table', cluster_by=['branch_id', 'vehicle_id']) }}

-- Grain: 1 vehicle x 1 calendar day x its status (SCD2 -> daily spine)
with status as (
    select * from {{ ref('stg_rental__vehicle_status_history') }}
    where vehicle_status not in ('sold', 'written_off')        -- already left the fleet
),

vehicles as (
    select vehicle_id, branch_id, model_id from {{ ref('stg_rental__vehicles') }}
)

select
    calendar_date,
    s.vehicle_id,
    v.branch_id,
    v.model_id,
    s.vehicle_status
from status s
cross join unnest(
    generate_date_array(
        s.valid_from,
        -- valid_to is EXCLUSIVE (first day of the next status) -> minus 1 day
        date_sub(coalesce(s.valid_to, date_add(date '{{ var("as_of_date") }}', interval 1 day)), interval 1 day)
    )
) as calendar_date
join vehicles v using (vehicle_id)
where calendar_date between date '{{ var("start_date") }}' and date '{{ var("as_of_date") }}'
