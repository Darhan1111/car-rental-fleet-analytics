-- Total revenue in the P&L must equal total invoiced amount (tolerance Rp 1).
-- Fails if an invoice falls in a month where its car has no row in int_vehicle_days.
with a as (select sum(revenue_billed) as x from {{ ref('fct_branch_monthly_pnl') }}),
     b as (select sum(amount) as x from {{ ref('stg_rental__invoices') }})
select a.x as pnl_revenue, b.x as invoiced
from a, b
where abs(a.x - b.x) > 1
