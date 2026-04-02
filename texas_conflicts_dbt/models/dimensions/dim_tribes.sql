with tribes as (
    select tribe_name from {{ ref('stg_tribes') }}
)

select
    row_number() over (order by tribe_name) as tribe_id,
    tribe_name,
    case
        when tribe_name in ('Comanche', 'Kiowa', 'Cheyenne', 'Arapaho') then 'Southern Plains'
        when tribe_name in ('Apache', 'Lipan Apache', 'Mescalero Apache') then 'Apache'
        when tribe_name in ('Cherokee', 'Delaware', 'Shawnee', 'Kickapoo') then 'Displaced Eastern'
        when tribe_name in ('Caddo', 'Wichita', 'Waco', 'Tawakoni', 'Kichai') then 'Caddoan'
        when tribe_name = 'Tonkawa' then 'Central Texas'
        when tribe_name = 'Karankawa' then 'Gulf Coast'
        when tribe_name in ('Quahadi', 'Nokoni', 'Kotsoteka', 'Yamparika', 'Penateka') then 'Comanche Band'
        else 'Other'
    end as tribe_group
from tribes
