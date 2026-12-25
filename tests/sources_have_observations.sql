-- 元の表の形が変わって値が取れなくなった指標と国があれば失敗する
select s.indicator, s.country_code, count(o.year) as years
from {{ ref('sources') }} s
left join {{ ref('observations') }} o using (indicator, country_code)
group by all
having count(o.year) < 5
