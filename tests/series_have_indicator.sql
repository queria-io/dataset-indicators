select s.indicator
from {{ ref('series') }} s
left join {{ ref('indicators') }} i using (indicator)
where i.indicator is null
