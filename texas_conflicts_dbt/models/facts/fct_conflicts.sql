with staged as (
    select * from {{ ref('stg_conflicts_raw') }}
),

tribes as (
    select tribe_id, tribe_name from {{ ref('dim_tribes') }}
),

conflict_tribe_ids as (
    select
        s.conflict_id,
        array_agg(t.tribe_id order by t.tribe_id) as tribe_ids
    from staged s
    cross join lateral unnest(string_to_array(s.tribes, ';')) as tribe_str
    inner join tribes t on trim(tribe_str) = t.tribe_name
    group by s.conflict_id
)

select
    s.conflict_id,
    s.name,
    s.date_text,
    s.conflict_date,
    s.year,
    s.decade,
    s.latitude,
    s.longitude,
    s.county,
    s.region,
    coalesce(cti.tribe_ids, array[]::int[]) as tribe_ids,
    s.us_force_type,
    null::text as us_commander,
    null::text as native_leader,
    s.us_casualties,
    s.native_casualties,
    s.outcome,
    s.description,
    s.source_url,
    now() as created_at
from staged s
left join conflict_tribe_ids cti on s.conflict_id = cti.conflict_id
