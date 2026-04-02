with source as (
    select * from {{ ref('stg_conflicts_raw') }}
)

select distinct
    county,
    region,
    avg(latitude) as latitude,
    avg(longitude) as longitude
from source
where county is not null and county != ''
    and latitude is not null
group by county, region
order by county
