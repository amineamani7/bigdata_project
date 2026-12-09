"""Paramètres partagés par les scripts Spark et DuckDB (mêmes règles = résultats comparables).

Deux modes d'exécution, choisis par la variable MODE :
  - onyxia : stockage S3 (MinIO) d'Onyxia, bucket = variable BUCKET (identifiant Onyxia)
  - local  : stockage sur disque dans data/lake/, avec la même arborescence que le bucket S3
Par défaut : onyxia si BUCKET est défini, sinon local.
"""
import getpass
import os
import socket

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUCKET = os.environ.get("BUCKET")
MODE = os.environ.get("MODE") or ("onyxia" if BUCKET else "local")
LOCAL = MODE == "local"
PREFIX = os.environ.get("PREFIX", "bigdata_project")

if LOCAL:
    LAKE = os.environ.get("LAKE_DIR", os.path.join(REPO, "data", "lake"))
    _ROOT = f"{LAKE}/{PREFIX}"
    SPARK_RAW, SPARK_OUT = f"{_ROOT}/raw/open_meteo", f"{_ROOT}/processed"
    DUCK_RAW, DUCK_OUT = SPARK_RAW, SPARK_OUT
    RUN_ID = f"local:{getpass.getuser()}@{socket.gethostname()}"
elif MODE == "onyxia":
    if not BUCKET:
        raise SystemExit("MODE=onyxia : définir BUCKET (votre identifiant Onyxia).")
    _ROOT = f"{BUCKET}/{PREFIX}"
    SPARK_RAW, SPARK_OUT = f"s3a://{_ROOT}/raw/open_meteo", f"s3a://{_ROOT}/processed"
    DUCK_RAW, DUCK_OUT = f"s3://{_ROOT}/raw/open_meteo", f"s3://{_ROOT}/processed"
    RUN_ID = BUCKET
else:
    raise SystemExit(f"MODE inconnu : {MODE} (valeurs possibles : local, onyxia)")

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


def duckdb_connect():
    """Connexion DuckDB ; en mode onyxia, configure l'accès S3 avec les identifiants du service."""
    import duckdb
    con = duckdb.connect()
    if LOCAL:
        return con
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
