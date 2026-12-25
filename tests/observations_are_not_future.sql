select * from {{ ref('observations') }} where year > year(current_date)
