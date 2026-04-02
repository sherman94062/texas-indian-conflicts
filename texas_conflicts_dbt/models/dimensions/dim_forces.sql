with force_types as (
    select distinct
        trim(unnest(string_to_array(us_force_type, ';'))) as force_name
    from {{ ref('stg_conflicts_raw') }}
    where us_force_type is not null and us_force_type != ''
)

select
    row_number() over (order by force_name) as force_id,
    force_name,
    case
        when force_name = 'Army' then 'Federal'
        when force_name = 'Texas Rangers' then 'State'
        when force_name in ('Settlers', 'Militia') then 'Civilian'
        else 'Other'
    end as force_category
from force_types
where force_name != ''
