select
    indicator,
    country_code,
    country_name_ja,
    country_name_en,
    is_comparable,
    note_ja,
    note_en,
    currency_code,
    source_tables,
    source_url,
    sql
from {{ ref('stg_sources') }}
order by indicator, country_code
