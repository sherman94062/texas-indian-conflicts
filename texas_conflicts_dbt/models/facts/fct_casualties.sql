with staged as (
    select * from {{ ref('stg_conflicts_raw') }}
)

select
    conflict_id,
    name as conflict_name,
    year,
    'US Forces' as side,
    us_force_type as force_detail,
    us_casualties as casualties
from staged
where us_casualties is not null

union all

select
    conflict_id,
    name as conflict_name,
    year,
    'Native Forces' as side,
    tribes as force_detail,
    native_casualties as casualties
from staged
where native_casualties is not null
