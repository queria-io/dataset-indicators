-- 元の表の形が変わって値が取れなくなった指標と国があれば失敗する
-- 所得の格差と貧困率は、調査が数年ごとの国があり、今の所得の定義の値が 2 年分しか無いことがある（日本は 2018・2021 年）
select s.indicator, s.country_code, count(o.year) as years
from {{ ref('series') }} s
left join {{ ref('observations') }} o using (indicator, country_code)
group by all
having count(o.year) < case when s.indicator in ('gini_coefficient', 'relative_poverty_rate') then 2 else 5 end
