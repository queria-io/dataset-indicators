select series_id
from {{ ref('series') }}
group by all
having count(*) > 1
