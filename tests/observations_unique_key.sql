select indicator, country_code, year
from {{ ref('observations') }}
group by all
having count(*) > 1
