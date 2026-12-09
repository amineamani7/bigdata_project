#!/usr/bin/env bash
# Étape 2 — Dépôt des données brutes dans le stockage objet.
#   mode onyxia : stockage S3 (MinIO) d'Onyxia, via le client `mc` (alias `s3` préconfiguré)
#   mode local  : copie dans data/lake/, avec la même arborescence que le bucket S3
# Mode par défaut : onyxia si BUCKET est défini, sinon local (forcer avec MODE=local|onyxia).
# Usage : bash src/02_upload_s3.sh                  (local)
#         BUCKET=<identifiant> bash src/02_upload_s3.sh   (onyxia)
set -euo pipefail
cd "$(dirname "$0")/.."

PREFIX="${PREFIX:-bigdata_project}"
MODE="${MODE:-$([ -n "${BUCKET:-}" ] && echo onyxia || echo local)}"

if [ "$MODE" = "local" ]; then
  DEST="${LAKE_DIR:-$PWD/data/lake}/${PREFIX}/raw"
  echo "[$(date '+%F %T')] Mode local ($(whoami)@$(hostname)) — destination ${DEST}"
  mkdir -p "$DEST"
  cp -R data/raw/. "$DEST/"
  echo; echo "[$(date '+%F %T')] Contenu du préfixe raw :"
  find "$DEST" -type f -exec ls -l {} \;
  echo; du -sh "$DEST"
else
  : "${BUCKET:?MODE=onyxia : définir BUCKET (votre identifiant Onyxia), ex: export BUCKET=jdupont}"
  DEST="s3/${BUCKET}/${PREFIX}/raw"
  echo "[$(date '+%F %T')] Utilisateur Onyxia : ${BUCKET} — destination ${DEST}"
  mc cp --recursive data/raw/ "${DEST}/"
  echo; echo "[$(date '+%F %T')] Contenu du préfixe raw :"
  mc ls --recursive "${DEST}/"
  echo; mc du "${DEST}/"
fi
