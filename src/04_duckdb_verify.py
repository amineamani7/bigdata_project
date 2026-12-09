"""
Étape 4 — Vérification indépendante avec DuckDB.

Recalcule le dataset final DIRECTEMENT depuis le JSON brut sur S3 (sans réutiliser le code
ni les sorties intermédiaires de Spark), puis le compare au résultat Spark
(processed/heat_days_comparison). Écart attendu : 0.

Usage :
    pip install -r requirements.txt
    export BUCKET=<identifiant>
    python src/04_duckdb_verify.py 2>&1 | tee evidence/logs/04_duckdb_verify.log
"""
import os
import sys
import time
from datetime import datetime

import duckdb

from common import (BUCKET, HEAT_THRESHOLD, P1, P2, PROCESSED_PATH, RAW_PATH,
                    TEMP_MAX, TEMP_MIN, TROPICAL_NIGHT, s3_endpoint)


def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{BUCKET}] {msg}", flush=True)


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"""
        CREATE SECRET onyxia (
            TYPE S3,
            KEY_ID '{os.environ["AWS_ACCESS_KEY_ID"]}',
            SECRET '{os.environ["AWS_SECRET_ACCESS_KEY"]}',
            SESSION_TOKEN '{os.environ.get("AWS_SESSION_TOKEN", "")}',
            ENDPOINT '{s3_endpoint()}',
            REGION '{os.environ.get("AWS_DEFAULT_REGION", "us-east-1")}',
            URL_STYLE 'path'
        )""")
    return con


DUCK_QUERY = f"""
WITH raw AS (
    SELECT regexp_extract(filename, '([^/]+)\\.json$', 1)      AS city,
           unnest(daily.time)                                  AS d,
           unnest(daily.temperature_2m_max)                    AS tmax,
           unnest(daily.temperature_2m_min)                    AS tmin
    FROM read_json('s3://{RAW_PATH}/*.json', filename = true)
),
dedup AS (                      -- une seule ligne par (ville, jour)
    SELECT city, CAST(d AS DATE) AS d, any_value(tmax) AS tmax, any_value(tmin) AS tmin
    FROM raw GROUP BY city, CAST(d AS DATE)
),
valid AS (                      -- même règle de validité que Spark
    SELECT * FROM dedup
    WHERE tmax IS NOT NULL AND tmin IS NOT NULL
      AND tmax BETWEEN {TEMP_MIN} AND {TEMP_MAX}
      AND tmin BETWEEN {TEMP_MIN} AND {TEMP_MAX}
      AND tmin <= tmax
),
by_year AS (
    SELECT city, year(d) AS y,
           count_if(tmax >= {HEAT_THRESHOLD}) AS heat,
           count_if(tmin >= {TROPICAL_NIGHT}) AS trop
    FROM valid GROUP BY city, year(d)
)
SELECT city,
       avg(heat) FILTER (WHERE y BETWEEN {P1[0]} AND {P1[1]}) AS heat_days_2000_2012,
       avg(heat) FILTER (WHERE y BETWEEN {P2[0]} AND {P2[1]}) AS heat_days_2013_2025,
       avg(trop) FILTER (WHERE y BETWEEN {P1[0]} AND {P1[1]}) AS tropical_nights_2000_2012,
       avg(trop) FILTER (WHERE y BETWEEN {P2[0]} AND {P2[1]}) AS tropical_nights_2013_2025
FROM by_year GROUP BY city ORDER BY city
"""


def main() -> None:
    con = connect()
    log(f"DuckDB {duckdb.__version__}")

    t = time.perf_counter()
    con.execute(f"CREATE TABLE duck AS {DUCK_QUERY}")
    t_duck = time.perf_counter() - t
    log(f"Recalcul DuckDB depuis le brut : {t_duck:.3f} s")
    print(con.sql("SELECT city, round(COLUMNS(* EXCLUDE city), 2) FROM duck"))

    con.execute(f"""CREATE TABLE spark AS
                    SELECT * FROM read_parquet('s3://{PROCESSED_PATH}/heat_days_comparison/*.parquet')""")
    con.execute("""
        CREATE TABLE diff AS
        SELECT coalesce(d.city, s.city) AS city,
               abs(d.heat_days_2000_2012       - s.heat_days_2000_2012)       AS e1,
               abs(d.heat_days_2013_2025       - s.heat_days_2013_2025)       AS e2,
               abs(d.tropical_nights_2000_2012 - s.tropical_nights_2000_2012) AS e3,
               abs(d.tropical_nights_2013_2025 - s.tropical_nights_2013_2025) AS e4
        FROM duck d FULL OUTER JOIN spark s ON d.city = s.city
    """)
    print(con.sql("SELECT * FROM diff ORDER BY city"))
    n_cities, max_err, n_null = con.execute("""
        SELECT count(*), max(greatest(e1, e2, e3, e4)),
               count(*) FILTER (WHERE e1 IS NULL OR e2 IS NULL OR e3 IS NULL OR e4 IS NULL)
        FROM diff""").fetchall()[0]

    log(f"Villes comparées : {n_cities} | écart absolu max : {max_err} | lignes non appariées : {n_null}")
    if n_null == 0 and max_err is not None and max_err < 1e-9:
        log("VERIFICATION OK : DuckDB (depuis le brut) == Spark (dataset final)")
    else:
        log("VERIFICATION ECHOUEE : les deux moteurs divergent")
        sys.exit(1)


if __name__ == "__main__":
    main()
