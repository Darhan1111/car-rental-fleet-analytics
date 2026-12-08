-- Long (unpivoted) P&L: 1 row per branch x month x P&L line.
-- Feeds the Looker Studio P&L table (rows = line items) and waterfall chart,
-- which both need the line item as a dimension. Costs are stored as negative numbers.
with pnl as (
    select * from {{ ref('fct_branch_monthly_pnl') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['pnl.branch_month_key', 'l.line_order']) }} as pnl_line_key,
    pnl.branch_month_key,
    pnl.month,
    pnl.branch_id,
    pnl.city,
    pnl.region,
    l.line_order,
    l.line_item,
    l.is_subtotal,
    l.amount
from pnl
cross join unnest([
    struct(1 as line_order, '1. Revenue'          as line_item, false as is_subtotal, pnl.revenue_billed                                as amount),
    struct(2 as line_order, '2. Vehicle opex'     as line_item, false as is_subtotal, -pnl.vehicle_opex                                 as amount),
    struct(3 as line_order, '3. Corporate opex'   as line_item, false as is_subtotal, -pnl.corporate_opex                               as amount),
    struct(4 as line_order, '4. Operating profit' as line_item, true  as is_subtotal, pnl.operating_profit                              as amount),
    struct(5 as line_order, '5. Depreciation'     as line_item, false as is_subtotal, -pnl.depreciation                                 as amount),
    struct(6 as line_order, '6. Losses'           as line_item, false as is_subtotal, -(pnl.loss_missing_parts + pnl.loss_pawn_recovery) as amount),
    struct(7 as line_order, '7. Net profit'       as line_item, true  as is_subtotal, pnl.net_profit                                    as amount)
]) as l
