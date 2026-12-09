#!/usr/bin/env bash
# Exécute tout le pipeline de bout en bout, en journalisant chaque étape dans evidence/logs/.
# Chaque étape est idempotente (écrasement des sorties) : en cas d'échec, relancer simplement
# l'étape concernée ou ce script entier.
# Usage : export BUCKET=<identifiant_onyxia> && bash src/run_all.sh
set -euo pipefail
: "${BUCKET:?Définir BUCKET (votre identifiant Onyxia)}"
cd "$(dirname "$0")/.."
mkdir -p evidence/logs

echo "== $(date '+%F %T') | utilisateur Onyxia : ${BUCKET} | hôte : $(hostname)"
python src/01_download.py          2>&1 | tee evidence/logs/01_download.log
bash   src/02_upload_s3.sh         2>&1 | tee evidence/logs/02_upload_s3.log
python src/03_spark_pipeline.py    2>&1 | tee evidence/logs/03_spark_run.log
python src/04_duckdb_verify.py     2>&1 | tee evidence/logs/04_duckdb_verify.log
python src/05_benchmark.py         2>&1 | tee evidence/logs/05_benchmark.log

echo; echo "== Contenu final du bucket :"
mc ls --recursive "s3/${BUCKET}/${PREFIX:-bigdata_project}/" | tee evidence/logs/06_bucket_content.log
