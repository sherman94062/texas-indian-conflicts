with conflicts as (
    select conflict_id, tribes from {{ ref('stg_conflicts_raw') }}
),

split_tribes as (
    select
        conflict_id,
        trim(unnest(string_to_array(tribes, ';'))) as tribe_name
    from conflicts
    where tribes is not null and tribes != ''
)

select distinct
    tribe_name
from split_tribes
where tribe_name != ''
order by tribe_name
