"""
Étape 5 (initiative) — Mesures : Spark vs DuckDB sur le volume réel, x10 et x100.

Sert à justifier le choix technique et la section « données 100 fois plus grandes » du rapport.
Le jeu propre (processed/daily_clean) est répliqué N fois (villes suffixées _1.._N),
écrit en Parquet local, puis la même agrégation est chronométrée avec les deux moteurs.

Usage :
    export BUCKET=<identifiant>
    python src/05_benchmark.py 2>&1 | tee evidence/logs/05_benchmark.log
Sortie : evidence/logs/05_benchmark.csv
"""
import csv
import os
import shutil
import time
from datetime import datetime

import duckdb
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from common import BUCKET, HEAT_THRESHOLD, PROCESSED_PATH, s3_endpoint

FACTORS = [1, 10, 100]
REPEATS = 3
BENCH_DIR = "/tmp/bench"
OUT_CSV = "evidence/logs/05_benchmark.csv"

AGG_SQL = f"""
SELECT city, year, count(*) AS n, sum(CASE WHEN temperature_2m_max >= {HEAT_THRESHOLD} THEN 1 ELSE 0 END) AS heat
FROM t WHERE is_valid GROUP BY city, year
"""


def log(msg):
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{BUCKET}] {msg}", flush=True)


def main():
    shutil.rmtree(BENCH_DIR, ignore_errors=True)
    os.makedirs(BENCH_DIR)
    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"""CREATE SECRET onyxia (TYPE S3,
        KEY_ID '{os.environ["AWS_ACCESS_KEY_ID"]}', SECRET '{os.environ["AWS_SECRET_ACCESS_KEY"]}',
        SESSION_TOKEN '{os.environ.get("AWS_SESSION_TOKEN", "")}', ENDPOINT '{s3_endpoint()}',
        REGION '{os.environ.get("AWS_DEFAULT_REGION", "us-east-1")}', URL_STYLE 'path')""")
    con.execute(f"""CREATE TABLE base AS SELECT * FROM read_parquet(
        's3://{PROCESSED_PATH}/daily_clean/*/*.parquet', hive_partitioning = true)""")
    log(f"Lignes de base : {con.execute('SELECT count(*) FROM base').fetchall()[0][0]}")

    for n in FACTORS:  # génération des volumes répliqués
        con.execute(f"""COPY (SELECT * REPLACE (city || '_' || CAST(i AS VARCHAR) AS city)
                              FROM base, range({n}) r(i))
                        TO '{BENCH_DIR}/x{n}.parquet' (FORMAT parquet)""")

    spark = (SparkSession.builder.master("local[*]").appName("bigdata_project-benchmark")
             .config("spark.sql.shuffle.partitions", "8").getOrCreate())
    spark.sparkContext.setLogLevel("WARN")

    rows = []
    for n in FACTORS:
        path = f"{BENCH_DIR}/x{n}.parquet"
        size_mb = os.path.getsize(path) / 1e6
        nrows = con.execute(f"SELECT count(*) FROM '{path}'").fetchall()[0][0]
        for engine in ("duckdb", "spark"):
            times = []
            for _ in range(REPEATS):
                t = time.perf_counter()
                if engine == "duckdb":
                    con.sql(f"CREATE OR REPLACE VIEW t AS SELECT * FROM '{path}'")
                    con.sql(AGG_SQL).fetchall()
                else:
                    spark.read.parquet(path).createOrReplaceTempView("t")
                    spark.sql(AGG_SQL).collect()
                times.append(time.perf_counter() - t)
            best = min(times)
            rows.append({"factor": n, "rows": nrows, "parquet_mb": round(size_mb, 2),
                         "engine": engine, "best_s": round(best, 3),
                         "median_s": round(sorted(times)[len(times) // 2], 3)})
            log(f"x{n:<4d} {nrows:>10,d} lignes {size_mb:7.2f} Mo | {engine:6s} | meilleur {best:.3f} s")

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    log(f"Résultats écrits dans {OUT_CSV}")
    spark.stop()


if __name__ == "__main__":
    main()
