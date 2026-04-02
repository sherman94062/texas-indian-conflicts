with source as (
    select * from {{ ref('texas_conflicts_raw') }}
)

select
    row_number() over (order by year, name) as conflict_id,
    name,
    date_text,
    case
        when date_text ~ '^\w+ \d{1,2},?\s*\d{4}$'
            then to_date(date_text, 'Month DD, YYYY')
        when date_text ~ '^\d{4}$'
            then make_date(date_text::int, 1, 1)
        else null
    end as conflict_date,
    year,
    decade,
    latitude,
    longitude,
    county,
    region,
    location,
    tribes,
    us_force_type,
    us_casualties,
    native_casualties,
    outcome,
    description,
    source_url
from source
where year is not null
