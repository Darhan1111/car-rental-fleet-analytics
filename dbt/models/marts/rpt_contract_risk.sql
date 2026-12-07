-- Business question #5: which ACTIVE contracts are most likely to go bad?
-- Scores come from ml/train_score.py (logistic regression on signing-time features only).
select
    c.contract_id,
    c.customer_id,
    c.branch_id,
    c.vehicle_id,
    c.model_name,
    c.vehicle_class,
    c.contract_type,
    c.contract_months,
    c.monthly_rate,
    c.start_date,
    c.planned_end_date,
    c.employment_type,
    c.deposit_months,
    c.amount_outstanding,
    c.max_days_late,
    s.risk_score,
    s.risk_band,
    s.model_version,
    s.model_auc,
    s.scored_at
from {{ ref('fct_contracts') }} c
join {{ source('rental_raw', 'contract_risk_scores') }} s using (contract_id)
where c.contract_status = 'active'
