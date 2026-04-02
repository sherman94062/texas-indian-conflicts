with outcomes as (
    select distinct outcome
    from {{ ref('stg_conflicts_raw') }}
    where outcome is not null and outcome != ''
)

select
    row_number() over (order by outcome) as outcome_id,
    outcome as outcome_name,
    case
        when outcome = 'US Victory' then 'Decisive'
        when outcome = 'Native Victory' then 'Decisive'
        when outcome = 'Inconclusive' then 'Indecisive'
        else 'Unknown'
    end as outcome_category
from outcomes
