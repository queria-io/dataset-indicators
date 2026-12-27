"""queria-io/vocabulary の indicators/<指標>.yml を読み、国ごとの SQL を Queria の公開データセットに対して実行する。

SQL と定義の説明は vocabulary に書く。ここには指標や国の一覧を持たない。
国の名前と通貨は Unicode の CLDR（Babel）から引く。
"""

import json
import logging
import os
import re
import subprocess
import tempfile
import textwrap
import urllib.request
from pathlib import Path

import duckdb
import yaml
from babel import Locale
from babel.numbers import get_currency_name, get_territory_currencies

VOCABULARY = "https://github.com/queria-io/vocabulary"
DATA = "https://data.queria.io/datasets/queria"
USER_AGENT = os.environ.get("QUERIA_USER_AGENT") or "queria-build"
LOCAL_CURRENCY = "local currency"


def read_vocabulary() -> tuple[list[dict], str]:
    """国ごとの値がある指標の一覧と、読んだコミット。市区町村や会社の値だけの指標（sources が無い）は除く。

    vocabulary も tabledoc.yml を持つので、リポジトリの中に置くとこのデータセットの説明として読まれる。外に取得し、読んだら消す。
    """
    with tempfile.TemporaryDirectory() as clone:
        subprocess.run(["git", "clone", "--quiet", "--depth=1", VOCABULARY, clone], check=True)
        commit = subprocess.run(["git", "-C", clone, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        files = sorted((Path(clone) / "indicators").glob("*.yml"))
        indicators = [yaml.safe_load(f.read_text(encoding="utf-8")) for f in files]
    return [i for i in indicators if i.get("sources")], commit


def tables_in(sql: str) -> list[str]:
    """SQL が読む表（データセット.スキーマ.テーブル）。出てきた順。"""
    return list(dict.fromkeys(re.findall(r"\b(?:FROM|JOIN)\s+(\w+\.\w+\.\w+)", sql, re.IGNORECASE)))


def connect(datasets: set[str], work: Path) -> duckdb.DuckDBPyConnection:
    """カタログを手元に写してから開く。読んでいる途中に元のデータセットが更新されても、同じバージョンを読み続ける。"""
    con = duckdb.connect(config={"custom_user_agent": USER_AGENT})
    con.sql("INSTALL ducklake; LOAD ducklake; INSTALL httpfs; LOAD httpfs")
    for name in sorted(datasets):
        catalog = work / f"{name}.db"
        request = urllib.request.Request(f"{DATA}/{name}/metadata.db", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=120) as response:
            catalog.write_bytes(response.read())
        con.sql(f"ATTACH 'ducklake:{catalog}' AS {name} (READ_ONLY, DATA_PATH '{DATA}/{name}/tables/', OVERRIDE_DATA_PATH true)")
    return con


def indicator_row(i: dict, commit: str) -> dict:
    same_as = i.get("same_as") or {}
    texts = {f"{key}_{language}": i[key][language] for key in ("title", "description", "unit") for language in ("ja", "en")}
    return {
        "indicator": i["name"],
        **texts,
        "worldbank_id": same_as.get("worldbank"),
        "data_commons_id": same_as.get("data_commons"),
        "source_url": f"{VOCABULARY}/blob/{commit}/indicators/{i['name']}.yml",
    }


def areas_of(s: dict) -> list[str]:
    """取り出し方が値を返す国。areas の SQL は、国の列（area）つきで多くの国の値を返す。"""
    return s.get("areas") or [s["area"]]


def country_sql(s: dict, area: str) -> str:
    """1 つの国の year と value を返す SQL。"""
    sql = s["sql"].strip()
    return f"SELECT year, value\nFROM (\n{textwrap.indent(sql, '  ')}\n)\nWHERE area = '{area}'" if "areas" in s else sql


def series_row(i: dict, s: dict, area: str) -> dict:
    currency = get_territory_currencies(area)[0] if i["unit"]["en"] == LOCAL_CURRENCY else None
    languages = ("ja", "en")
    return {
        "indicator": i["name"],
        "country_code": area,
        **{f"country_name_{l}": Locale(l).territories[area] for l in languages},
        **{f"unit_{l}": get_currency_name(currency, locale=l) if currency else i["unit"][l] for l in languages},
        "currency_code": currency,
        "is_comparable": s.get("comparable", True),
        **{f"note_{l}": s["note"][l] for l in languages},
        **{f"source_name_{l}": s["source"]["title"][l] for l in languages},
        "source_url": s["source"]["url"],
        "source_tables": tables_in(s["sql"]),
        "sql": country_sql(s, area),
    }


def values(con: duckdb.DuckDBPyConnection, i: dict, s: dict) -> list[dict]:
    """取り出し方を 1 回実行し、書いてある国の値だけを返す。"""
    area = "area" if "areas" in s else f"'{s['area']}'"
    fetched = con.sql(f"SELECT {area} AS area, year, value FROM ({s['sql']})").fetchall()
    # NULL は SQL の外で除く。WHERE に書くと結合の条件に入り、年だけの結合が先に動いて、1 つの SQL に 9 分かかることがある
    rows = [{"indicator": i["name"], "country_code": a, "year": year, "value": value} for a, year, value in fetched if a in areas_of(s) and value is not None]
    logging.info(f"{i['name']} {' '.join(areas_of(s))}: {len(rows)}")
    return rows


def write(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False, default=float) + "\n" for row in rows), encoding="utf-8")


def fetch_all(data: Path) -> None:
    work = data / "work"
    work.mkdir(parents=True, exist_ok=True)
    indicators, commit = read_vocabulary()
    sources = [(i, s) for i in indicators for s in i["sources"]]
    series = [series_row(i, s, area) for i, s in sources for area in areas_of(s)]
    con = connect({t.split(".")[0] for s in series for t in s["source_tables"]}, work)
    write(data / "observations.ndjson", [row for i, s in sources for row in values(con, i, s)])
    write(data / "series.ndjson", series)
    write(data / "indicators.ndjson", [indicator_row(i, commit) for i in indicators])
