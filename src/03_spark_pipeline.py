"""
Étape 3 — Pipeline PySpark : raw JSON (S3) -> contrôles qualité -> données propres -> indicateurs.

Entrée  : <racine>/bigdata_project/raw/open_meteo/*.json
Sorties : <racine>/bigdata_project/processed/
  (racine = s3a://<BUCKET> en mode onyxia, data/lake en mode local)
            daily_clean/            Parquet, 1 ligne = 1 ville x 1 jour (partitionné par ville)
            quality_report/         CSV, nombre de lignes touchées par chaque problème
            heat_days_by_year/      Parquet + CSV, indicateurs annuels par ville
            heat_days_comparison/   Parquet + CSV, DATASET FINAL (2000-2012 vs 2013-2025)
            _metrics/spark_run/     JSON, temps d'exécution par étape

Usage :
    python src/03_spark_pipeline.py                         # mode local
    BUCKET=<identifiant> python src/03_spark_pipeline.py    # mode onyxia
"""
import os
import time
from datetime import datetime

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

from common import (HEAT_THRESHOLD, LOCAL, P1, P2, RUN_ID, SPARK_OUT, SPARK_RAW,
                    TEMP_MAX, TEMP_MIN, TROPICAL_NIGHT, VARS, s3_endpoint)

RAW = f"{SPARK_RAW}/"
OUT = SPARK_OUT
timings = {}


def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] [{RUN_ID}] {msg}", flush=True)


class step:
    """Chronomètre une étape et l'enregistre dans `timings`."""
    def __init__(self, name): self.name = name
    def __enter__(self): self.t = time.perf_counter(); log(f">>> {self.name}")
    def __exit__(self, *a):
        timings[self.name] = round(time.perf_counter() - self.t, 3)
        log(f"<<< {self.name} ({timings[self.name]} s)")


def build_spark() -> SparkSession:
    b = SparkSession.builder.appName("bigdata_project-heat-days")
    master = os.environ.get("SPARK_MASTER") or ("local[*]" if LOCAL else None)
    if master:
        b = b.master(master)
    b = (b.config("spark.sql.session.timeZone", "Europe/Paris")
          .config("spark.sql.shuffle.partitions", os.environ.get("SHUFFLE_PARTITIONS", "8")))
    if LOCAL:
        return b.getOrCreate()
    b = (b.config("spark.hadoop.fs.s3a.endpoint", f"https://{s3_endpoint()}")
          .config("spark.hadoop.fs.s3a.path.style.access", "true"))
    if os.environ.get("AWS_ACCESS_KEY_ID"):
        b = (b.config("spark.hadoop.fs.s3a.access.key", os.environ["AWS_ACCESS_KEY_ID"])
              .config("spark.hadoop.fs.s3a.secret.key", os.environ["AWS_SECRET_ACCESS_KEY"]))
    if os.environ.get("AWS_SESSION_TOKEN"):
        b = (b.config("spark.hadoop.fs.s3a.session.token", os.environ["AWS_SESSION_TOKEN"])
              .config("spark.hadoop.fs.s3a.aws.credentials.provider",
                      "org.apache.hadoop.fs.s3a.TemporaryAWSCredentialsProvider"))
    return b.getOrCreate()


def period_col(year_col):
    return (F.when(year_col.between(*P1), F.lit(f"P1_{P1[0]}_{P1[1]}"))
             .when(year_col.between(*P2), F.lit(f"P2_{P2[0]}_{P2[1]}")))


def main() -> None:
    t0 = time.perf_counter()
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")
    log(f"Spark {spark.version} — master={spark.sparkContext.master} — appId={spark.sparkContext.applicationId}")

    # ------------------------------------------------------------------ 1. Lecture du brut
    with step("1_read_raw"):
        raw = (spark.read.option("multiLine", True).option("pathGlobFilter", "*.json").json(RAW)
               .withColumn("source_file", F.input_file_name())
               .withColumn("city", F.regexp_extract("source_file", r"([^/]+)\.json$", 1)))
        log(f"Fichiers bruts lus : {raw.count()}")
        raw.select("city", "latitude", "longitude", "elevation").orderBy("city").show(20, False)

    # ------------------------------------------------------------------ 2. Mise à plat (tableaux -> lignes)
    with step("2_flatten"):
        long = raw.select("city", "latitude", "longitude", "elevation", "daily",
                          F.posexplode("daily.time").alias("pos", "date_str"))
        for v in VARS:
            long = long.withColumn(v, F.expr(f"daily.{v}[pos]").cast("double"))
        long = (long.drop("daily", "pos")
                    .withColumn("date", F.to_date("date_str"))
                    .withColumn("year", F.year("date")))
        long.cache()
        n_rows = long.count()
        log(f"Lignes après mise à plat : {n_rows}")

    # ------------------------------------------------------------------ 3. Contrôles qualité
    with step("3_quality_checks"):
        tmax, tmin, tmean = (F.col("temperature_2m_max"), F.col("temperature_2m_min"),
                             F.col("temperature_2m_mean"))
        dup_w = Window.partitionBy("city", "date").orderBy("date_str")
        long = long.withColumn("_rank", F.row_number().over(dup_w))

        checks = {
            "date_non_parsable": F.col("date").isNull(),
            "doublon_ville_date": F.col("_rank") > 1,
            "tmax_nul": tmax.isNull(),
            "tmin_nul": tmin.isNull(),
            "tmean_nul": tmean.isNull(),
            "precip_nul": F.col("precipitation_sum").isNull(),
            "vent_nul": F.col("wind_speed_10m_max").isNull(),
            "temp_hors_bornes": (~tmax.between(TEMP_MIN, TEMP_MAX)) | (~tmin.between(TEMP_MIN, TEMP_MAX)),
            "tmin_sup_tmax": tmin > tmax,
            "tmean_hors_[tmin,tmax]": (tmean < tmin) | (tmean > tmax),
            "precip_negative": F.col("precipitation_sum") < 0,
        }
        agg = long.agg(*[F.sum(F.when(c, 1).otherwise(0)).alias(k) for k, c in checks.items()]).first()
        quality = [(k, int(agg[k] or 0)) for k in checks]

        # Jours manquants : écart entre jours attendus (calendrier) et jours présents par ville
        span = long.groupBy("city").agg(F.min("date").alias("dmin"), F.max("date").alias("dmax"),
                                        F.countDistinct("date").alias("n"))
        missing = span.select(F.sum(F.datediff("dmax", "dmin") + 1 - F.col("n"))).first()[0]
        quality.append(("jours_manquants_calendrier", int(missing or 0)))

        for k, n in quality:
            log(f"  qualité | {k:28s} | {n:7d} lignes | {100 * n / n_rows:6.3f} %")
        if dict(quality)["tmax_nul"]:
            log("  exemples de lignes avec Tmax nul :")
            long.filter(tmax.isNull()).select("city", "date", *VARS).show(5, False)

    # ------------------------------------------------------------------ 4. Nettoyage
    with step("4_clean"):
        clean = (long.filter(F.col("_rank") == 1)                  # dédoublonnage (ville, date)
                     .filter(F.col("date").isNotNull())
                     .withColumn("is_valid",                       # règle de validité commune Spark/DuckDB
                                 tmax.isNotNull() & tmin.isNotNull()
                                 & tmax.between(TEMP_MIN, TEMP_MAX) & tmin.between(TEMP_MIN, TEMP_MAX)
                                 & (tmin <= tmax))
                     .drop("_rank", "date_str"))
        n_valid = clean.filter("is_valid").count()
        log(f"Lignes conservées : {clean.count()} dont valides pour les indicateurs : {n_valid}")
        (clean.repartition("city").write.mode("overwrite")
              .partitionBy("city").parquet(f"{OUT}/daily_clean"))
        (spark.createDataFrame(quality, ["controle", "lignes_concernees"])
              .withColumn("total_lignes", F.lit(n_rows))
              .coalesce(1).write.mode("overwrite").option("header", True).csv(f"{OUT}/quality_report"))

    # ------------------------------------------------------------------ 5. Indicateurs
    with step("5_aggregate"):
        valid = clean.filter("is_valid")
        by_year = (valid.groupBy("city", "year").agg(
                        F.count("*").alias("n_days_valid"),
                        F.sum(F.when(tmax >= HEAT_THRESHOLD, 1).otherwise(0)).alias("heat_days"),
                        F.sum(F.when(tmin >= TROPICAL_NIGHT, 1).otherwise(0)).alias("tropical_nights"),
                        F.round(F.max(tmax), 1).alias("tmax_record"),
                        F.round(F.sum("precipitation_sum"), 1).alias("precip_total_mm"))
                   .withColumn("period", period_col(F.col("year")))
                   .orderBy("city", "year"))
        by_year.cache()

        by_period = (by_year.groupBy("city", "period").agg(
                        F.count("*").alias("n_years"),
                        F.avg("heat_days").alias("avg_heat_days"),
                        F.avg("tropical_nights").alias("avg_tropical_nights")))
        p1, p2 = f"P1_{P1[0]}_{P1[1]}", f"P2_{P2[0]}_{P2[1]}"
        comparison = (by_period.groupBy("city")
                      .pivot("period", [p1, p2])
                      .agg(F.first("avg_heat_days").alias("heat"),
                           F.first("avg_tropical_nights").alias("trop")))
        comparison = (comparison
                      .withColumnRenamed(f"{p1}_heat", "heat_days_2000_2012")
                      .withColumnRenamed(f"{p2}_heat", "heat_days_2013_2025")
                      .withColumnRenamed(f"{p1}_trop", "tropical_nights_2000_2012")
                      .withColumnRenamed(f"{p2}_trop", "tropical_nights_2013_2025")
                      .withColumn("delta_heat_days", F.col("heat_days_2013_2025") - F.col("heat_days_2000_2012"))
                      .withColumn("delta_tropical_nights",
                                  F.col("tropical_nights_2013_2025") - F.col("tropical_nights_2000_2012"))
                      .orderBy(F.desc("delta_heat_days")))

        by_year.write.mode("overwrite").parquet(f"{OUT}/heat_days_by_year")
        by_year.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{OUT}/heat_days_by_year_csv")
        comparison.write.mode("overwrite").parquet(f"{OUT}/heat_days_comparison")
        comparison.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{OUT}/heat_days_comparison_csv")

        log("DATASET FINAL — moyenne annuelle de jours >= 30 °C et de nuits >= 20 °C :")
        comparison.select("city", *[F.round(c, 2).alias(c) for c in comparison.columns if c != "city"]).show(20, False)
        log("Top 5 des années les plus chaudes (toutes villes) :")
        by_year.groupBy("year").agg(F.sum("heat_days").alias("heat_days_10_villes")) \
               .orderBy(F.desc("heat_days_10_villes")).show(5, False)

    timings["total"] = round(time.perf_counter() - t0, 3)
    (spark.createDataFrame([(k, float(v)) for k, v in timings.items()], ["step", "seconds"])
          .withColumn("run_at", F.lit(datetime.now().isoformat(timespec="seconds")))
          .withColumn("run_id", F.lit(RUN_ID))
          .coalesce(1).write.mode("overwrite").json(f"{OUT}/_metrics/spark_run"))
    log(f"Temps par étape (s) : {timings}")
    log("Pipeline Spark terminé.")
    if os.environ.get("KEEP_SPARK_UI"):   # pour la capture de l'interface Spark (onglet Jobs)
        input(f"Spark UI : {spark.sparkContext.uiWebUrl} — appuyer sur Entrée pour terminer… ")
    spark.stop()


if __name__ == "__main__":
    main()
