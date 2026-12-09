# Jours de forte chaleur dans 10 grandes villes françaises (2000–2025)

**Auteurs :** AMANI Amine — BOUKHARTA BADR (Groupe Gr04)

**Prérequis :** compte Onyxia (SSP Cloud) · service **jupyter-pyspark** (Python 3, Spark 3.x, client `mc` et identifiants S3 préconfigurés) · `pip install -r requirements.txt` (DuckDB) · accès Internet sortant vers `archive-api.open-meteo.com`.

**Dataset :** Open-Meteo Historical Weather API (réanalyse ERA5 / ECMWF), données journalières 2000-01-01 → 2025-12-31 pour 10 villes (Paris, Marseille, Lyon, Toulouse, Nice, Nantes, Montpellier, Strasbourg, Bordeaux, Lille) ; variables Tmax, Tmin, Tmoyenne, précipitations, vent max.
URL : <https://open-meteo.com/en/docs/historical-weather-api> · Licence : **CC BY 4.0** (« Weather data by Open-Meteo.com ») · Téléchargé le : **JJ/12/2026** · Taille brute : **X,XX Mo** (10 fichiers JSON, voir `data/raw/MANIFEST.csv`).

**Problématique :** Le nombre annuel moyen de jours de forte chaleur (Tmax ≥ 30 °C) et de nuits tropicales (Tmin ≥ 20 °C) a-t-il augmenté entre 2000–2012 et 2013–2025 dans les 10 plus grandes villes françaises ? Si oui, de combien de jours par an, et quelles villes sont les plus touchées ?

**Chemins S3** (bucket = identifiant Onyxia) :

| Données | Chemin |
|---|---|
| Brutes | `s3://<BUCKET>/bigdata_project/raw/open_meteo/*.json`, `raw/MANIFEST.csv` |
| Propres | `s3://<BUCKET>/bigdata_project/processed/daily_clean/` (Parquet, partitionné par ville) |
| Qualité | `s3://<BUCKET>/bigdata_project/processed/quality_report/` (CSV) |
| **Final** | `s3://<BUCKET>/bigdata_project/processed/heat_days_comparison/` (+ `_csv`) |
| Annuel | `s3://<BUCKET>/bigdata_project/processed/heat_days_by_year/` (+ `_csv`) |

**Reproduction** (terminal du service jupyter-pyspark) :

```bash
git clone <URL_DU_DEPOT> && cd bigdata_project
pip install -r requirements.txt
export BUCKET=<identifiant_onyxia>          # ex. jdupont
bash src/run_all.sh                          # tout le pipeline, journaux dans evidence/logs/
```

Étape par étape : `python src/01_download.py` (téléchargement + contrôle 1–5 Mo) → `bash src/02_upload_s3.sh` (dépôt S3) → `python src/03_spark_pipeline.py` (qualité, nettoyage, indicateurs) → `python src/04_duckdb_verify.py` (vérification indépendante, doit afficher `VERIFICATION OK`) → `python src/05_benchmark.py` (mesures Spark vs DuckDB, ×1/×10/×100).

**Relance :** toutes les étapes écrasent leurs sorties (`mode overwrite`), on peut donc relancer n'importe laquelle seule. Si les identifiants S3 ont expiré (jetons temporaires Onyxia), redémarrer le service ou recharger les variables `AWS_*` depuis « Mon compte → Connexion au stockage ». Le master Spark par défaut est celui du service Onyxia ; on peut le forcer avec `export SPARK_MASTER=local[*]`.
