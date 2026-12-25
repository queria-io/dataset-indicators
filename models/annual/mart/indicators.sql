select
    indicator,
    title_ja,
    title_en,
    description_ja,
    description_en,
    unit_ja,
    unit_en,
    worldbank_id,
    data_commons_id,
    source_url
from {{ ref('stg_indicators') }}
order by indicator
