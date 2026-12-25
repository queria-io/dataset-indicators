select s.indicator
from {{ ref('sources') }} s
left join {{ ref('indicators') }} i using (indicator)
where i.indicator is null
