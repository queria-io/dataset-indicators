{# 国と指標を 1 つ決めると 1 行で答えが出るように、値の一覧と最新の値も持つ #}

with observations as (
    select
        indicator,
        country_code,
        max(year) as latest_year,
        arg_max(value, year) as latest_value,
        list({'year': year, 'value': value} order by year) as observations
    from {{ ref('stg_observations') }}
    group by all
)

select
    s.country_code || '-' || s.indicator as series_id,
    s.country_code,
    s.indicator,
    s.country_name_ja,
    s.country_name_en,
    i.title_ja,
    i.title_en,
    o.latest_year,
    o.latest_value,
    s.unit_ja,
    s.unit_en,
    s.currency_code,
    o.observations,
    s.is_comparable,
    s.note_ja,
    s.note_en,
    s.source_name_ja,
    s.source_name_en,
    s.source_url,
    s.source_tables,
    s.sql
from {{ ref('stg_series') }} s
join {{ ref('stg_indicators') }} i using (indicator)
left join observations o using (indicator, country_code)
order by s.country_code, s.indicator
