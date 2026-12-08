-- The non-subtotal lines of rpt_pnl_long must add up to net_profit for every branch-month.
with lines as (
    select branch_month_key, sum(amount) as sum_lines
    from {{ ref('rpt_pnl_long') }}
    where not is_subtotal
    group by 1
)

select l.branch_month_key, l.sum_lines, p.net_profit
from lines l
join {{ ref('fct_branch_monthly_pnl') }} p using (branch_month_key)
where abs(l.sum_lines - p.net_profit) > 1
