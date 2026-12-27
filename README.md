# 国を比べるための主要な指標

GDP・物価・貿易・失業率・賃金・住宅価格・所得の格差・人口・平均寿命・温室効果ガスの排出量・目的別の政府支出など 35 の指標を、国ごと年ごとに 1 つの表にまとめたデータセットです。OECD の加盟 38 か国、アルゼンチン・ブラジル・中国・インド・インドネシア・ロシア・サウジアラビア・南アフリカ、EU（27 か国の合計）を収録しています。国によって、値の無い指標があります。

| テーブル | 内容 |
| --- | --- |
| `annual.observations` | 指標×国×年の値 |
| `annual.series` | 国と指標の組ごとの、最新の値・年ごとの推移・単位・出典・定義の違い |
| `annual.indicators` | 指標の題名・定義・単位 |

指標の定義と、国ごとに値を取る SQL は [queria-io/vocabulary の indicators/](https://github.com/queria-io/vocabulary/tree/main/indicators) にあります。このデータセットは、その SQL を毎日実行した結果です。

## 出典と利用条件

値は次の配布元の統計から取り、Queria が加工しています。国と指標ごとの出典は `annual.series` の `source_name_ja` と `source_url` にあります。

| 配布元 | 利用条件 |
| --- | --- |
| OECD | [OECD Terms and Conditions](https://www.oecd.org/en/about/terms-conditions.html) |
| Eurostat | [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice) |
| 英国国家統計局 | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) |
| カナダ統計局 | [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence) |
| スウェーデン統計局 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 米国労働統計局・米国経済分析局 | パブリックドメイン |
| 内閣府・総務省統計局 | 公共データ利用規約（第1.0版）・政府標準利用規約（第2.0版） |
| 世界銀行「世界開発指標」 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| 国際労働機関（ILO） | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| 国連 World Population Prospects | [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/) |

カナダ統計局の値を使うときは、次の文を示してください: Adapted from Statistics Canada, 統計表の題名, 公表日. This does not constitute an endorsement by Statistics Canada of this product.

## 使い方

失業率を国ごとに並べる:

```sql
SELECT o.year, s.country_name_ja, o.value
FROM indicators.annual.observations o
JOIN indicators.annual.series s USING (indicator, country_code)
WHERE o.indicator = 'unemployment_rate' AND s.is_comparable AND o.year >= 2000
ORDER BY o.year, o.country_code;
```

米国の失業率の最新の値・推移・単位・出典を 1 行で取る:

```sql
SELECT title_ja, latest_year, latest_value, unit_ja, observations, source_name_ja, source_url
FROM indicators.annual.series
WHERE country_code = 'US' AND indicator = 'unemployment_rate';
```

日本の指標ごとの最新の値と、定義の注意:

```sql
SELECT title_ja, latest_year, latest_value, unit_ja, note_ja
FROM indicators.annual.series
WHERE country_code = 'JP'
ORDER BY indicator;
```

名目 GDP の伸びを、2015 年を 100 とした指数で比べる:

```sql
SELECT country_code, year, 100 * value / max(value) FILTER (year = 2015) OVER (PARTITION BY country_code) AS index_2015
FROM indicators.annual.observations
WHERE indicator = 'gdp_nominal'
ORDER BY country_code, year;
```

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
