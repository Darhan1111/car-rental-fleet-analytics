-- Each vehicle must have exactly one status per day. Returns rows = failure.
select vehicle_id, calendar_date, count(*) as n
from {{ ref('int_vehicle_days') }}
group by 1, 2
having count(*) > 1
