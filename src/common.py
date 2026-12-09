"""Paramètres partagés par les scripts Spark et DuckDB (mêmes règles = résultats comparables)."""
import os

BUCKET = os.environ.get("BUCKET")
if not BUCKET:
    raise SystemExit("Définir la variable d'environnement BUCKET (votre identifiant Onyxia).")
PREFIX = os.environ.get("PREFIX", "bigdata_project")

RAW_PATH = f"{BUCKET}/{PREFIX}/raw/open_meteo"
PROCESSED_PATH = f"{BUCKET}/{PREFIX}/processed"

VARS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_max",
]

# Règles métier (identiques dans Spark et DuckDB)
HEAT_THRESHOLD = 30.0       # jour de chaleur : Tmax >= 30 °C
TROPICAL_NIGHT = 20.0       # nuit tropicale : Tmin >= 20 °C
TEMP_MIN, TEMP_MAX = -40.0, 50.0   # bornes de plausibilité en France métropolitaine
P1 = (2000, 2012)           # période de référence
P2 = (2013, 2025)           # période récente


def s3_endpoint() -> str:
    """Endpoint MinIO d'Onyxia, sans schéma (ex: minio.lab.sspcloud.fr)."""
    ep = os.environ.get("AWS_S3_ENDPOINT", "minio.lab.sspcloud.fr")
    return ep.replace("https://", "").replace("http://", "").rstrip("/")
