# Jours de forte chaleur dans 10 grandes villes françaises (2000–2025)

**Auteurs :** AMANI Amine — BOUKHARTA BADR (Groupe Gr04)

**Prérequis :** Python ≥ 3.10 · Java 17+ (pour Spark) · `pip install -r requirements.txt pyspark` (DuckDB, PySpark) · accès Internet vers `archive-api.open-meteo.com`. *Mode Onyxia (optionnel)* : service **jupyter-pyspark** (Spark, client `mc` et identifiants S3 préconfigurés).

**Dataset :** Open-Meteo Historical Weather API (réanalyse ERA5 / ECMWF), données journalières 2000-01-01 → 2025-12-31 pour 10 villes (Paris, Marseille, Lyon, Toulouse, Nice, Nantes, Montpellier, Strasbourg, Bordeaux, Lille) ; variables Tmax, Tmin, Tmoyenne, précipitations, vent max.
URL : <https://open-meteo.com/en/docs/historical-weather-api> · Licence : **CC BY 4.0** (« Weather data by Open-Meteo.com ») · Téléchargé le : **11/12/2026** · Taille brute : **3,52 Mo** (3 519 427 octets) (10 fichiers JSON, voir `data/raw/MANIFEST.csv`).

**Problématique :** Le nombre annuel moyen de jours de forte chaleur (Tmax ≥ 30 °C) et de nuits tropicales (Tmin ≥ 20 °C) a-t-il augmenté entre 2000–2012 et 2013–2025 dans les 10 plus grandes villes françaises ? Si oui, de combien de jours par an, et quelles villes sont les plus touchées ?

**Chemins de stockage** —  `<racine>` = `data/lake` en mode local (même arborescence qu'un bucket), `s3://<BUCKET>` en mode Onyxia :

| Données | Chemin |
|---|---|
| Brutes | `<racine>/bigdata_project/raw/open_meteo/*.json`, `raw/MANIFEST.csv` |
| Propres | `<racine>/bigdata_project/processed/daily_clean/` (Parquet, partitionné par ville) |
| Qualité | `<racine>/bigdata_project/processed/quality_report/` (CSV) |
| **Final** | `<racine>/bigdata_project/processed/heat_days_comparison/` (+ `_csv`) |
| Annuel | `<racine>/bigdata_project/processed/heat_days_by_year/` (+ `_csv`) |

**Reproduction en local** (Linux, macOS ou GitHub Codespace — l'exécution de référence, dont les journaux sont dans `evidence/logs/`, a été faite dans un Codespace) :

```bash
git clone https://github.com/amineamani7/bigdata_project.git && cd bigdata_project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pyspark
bash src/run_all.sh                          # tout le pipeline, journaux dans evidence/logs/
```

Sur macOS, installer Java avec `brew install openjdk@17` si `java -version` échoue. **Mode Onyxia** : dans le terminal du service, `export BUCKET=<identifiant_onyxia>` puis `bash src/run_all.sh` (stockage S3 au lieu de `data/lake`).

Étape par étape : `python src/01_download.py` (téléchargement + contrôle 1–5 Mo) → `bash src/02_upload_s3.sh` (dépôt dans le stockage) → `python src/03_spark_pipeline.py` (qualité, nettoyage, indicateurs) → `python src/04_duckdb_verify.py` (vérification indépendante, doit afficher `VERIFICATION OK`) → `python src/05_benchmark.py` (mesures Spark vs DuckDB, ×1/×10/×100).

**Relance :** toutes les étapes écrasent leurs sorties (`mode overwrite`), on peut donc relancer n'importe laquelle seule. Si les identifiants S3 ont expiré (jetons temporaires Onyxia), redémarrer le service ou recharger les variables `AWS_*` depuis « Mon compte → Connexion au stockage ». En local, Spark tourne en `local[*]` ; sur Onyxia, le master est celui du service (forçable avec `export SPARK_MASTER=...`). Pour tout recommencer en local : `rm -rf data/`.
