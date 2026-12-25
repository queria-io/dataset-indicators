{# 平均や割り算の値は、足す順番で末尾の桁が変わる。同じ入力から同じ行ができるように、有効数字を 12 桁にそろえる #}

select
    indicator,
    country_code,
    year,
    format('{:.12g}', value)::double as value
from {{ ref('raw_observations') }}
