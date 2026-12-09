#!/usr/bin/env bash
# Exécute tout le pipeline de bout en bout, en journalisant chaque étape dans evidence/logs/.
# Chaque étape est idempotente (écrasement des sorties) : en cas d'échec, relancer simplement
# l'étape concernée ou ce script entier.
# Usage : bash src/run_all.sh                              (mode local, stockage data/lake/)
#         export BUCKET=<identifiant_onyxia> && bash src/run_all.sh   (mode onyxia, stockage S3)
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUNBUFFERED=1   # affichage en direct malgré le tee
export MODE="${MODE:-$([ -n "${BUCKET:-}" ] && echo onyxia || echo local)}"
PREFIX="${PREFIX:-bigdata_project}"
PY="${PYTHON:-python3}"
mkdir -p evidence/logs

echo "== $(date '+%F %T') | mode : ${MODE} | utilisateur : ${BUCKET:-$(whoami)} | hôte : $(hostname)"
$PY src/01_download.py          2>&1 | tee evidence/logs/01_download.log
bash src/02_upload_s3.sh        2>&1 | tee evidence/logs/02_upload_s3.log
$PY src/03_spark_pipeline.py    2>&1 | tee evidence/logs/03_spark_run.log
$PY src/04_duckdb_verify.py     2>&1 | tee evidence/logs/04_duckdb_verify.log
$PY src/05_benchmark.py         2>&1 | tee evidence/logs/05_benchmark.log

echo; echo "== Contenu final du stockage :"
if [ "$MODE" = "local" ]; then
  find "${LAKE_DIR:-$PWD/data/lake}/${PREFIX}" -type f ! -name '.*' -exec ls -l {} \; | tee evidence/logs/06_bucket_content.log
else
  mc ls --recursive "s3/${BUCKET}/${PREFIX}/" | tee evidence/logs/06_bucket_content.log
fi
