-- Test that at least 80% of conflicts have geocoded coordinates
select 1
from (
    select
        count(*) as total,
        count(latitude) as geocoded
    from {{ ref('fct_conflicts') }}
) counts
where geocoded::float / nullif(total, 0) < 0.8
