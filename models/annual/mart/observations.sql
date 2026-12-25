select
    o.indicator,
    o.country_code,
    o.year,
    o.value,
    s.source_url
from {{ ref('stg_observations') }} o
join {{ ref('stg_sources') }} s using (indicator, country_code)
order by o.indicator, o.country_code, o.year
