-- Test that all conflicts fall within the expected date range
-- Allows 1750+ for notable precursor events (e.g. San Saba 1758)
select *
from {{ ref('fct_conflicts') }}
where year < 1750 or year > 1900
