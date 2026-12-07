-- Grain: 1 invoice, with contract & customer attributes for collections analysis
select
    i.*,
    c.branch_id,
    c.vehicle_id,
    c.customer_id,
    c.contract_type,
    ce.employment_type,
    ce.deposit_months,
    ce.vehicle_class,
    date_trunc(i.invoice_date, month) as invoice_month
from {{ ref('int_invoice_payments') }} i
join {{ ref('stg_rental__contracts') }} c using (contract_id)
join {{ ref('int_contracts_enriched') }} ce using (contract_id)
