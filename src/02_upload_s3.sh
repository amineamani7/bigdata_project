#!/usr/bin/env bash
# Étape 2 — Dépôt des données brutes sur le stockage S3 (MinIO) d'Onyxia.
# Le client `mc` et l'alias `s3` sont préconfigurés dans les services Onyxia.
# Usage : BUCKET=<votre_identifiant_onyxia> bash src/02_upload_s3.sh
set -euo pipefail

: "${BUCKET:?Définir BUCKET (votre identifiant Onyxia), ex: export BUCKET=jdupont}"
PREFIX="${PREFIX:-bigdata_project}"
DEST="s3/${BUCKET}/${PREFIX}/raw"

echo "[$(date '+%F %T')] Utilisateur Onyxia : ${BUCKET} — destination ${DEST}"
mc cp --recursive data/raw/ "${DEST}/"

echo; echo "[$(date '+%F %T')] Contenu du préfixe raw :"
mc ls --recursive "${DEST}/"
echo; mc du "${DEST}/"
