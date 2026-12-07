-- Grain: 1 contract. Official mart for BI & ML (ml/train_score.py reads this table).
select * from {{ ref('int_contracts_enriched') }}
