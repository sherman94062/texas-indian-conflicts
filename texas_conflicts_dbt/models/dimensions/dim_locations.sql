select
    row_number() over (order by county) as location_id,
    county,
    region,
    round(latitude::numeric, 6) as latitude,
    round(longitude::numeric, 6) as longitude
from {{ ref('stg_locations') }}
