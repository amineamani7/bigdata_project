Jours de forte chaleur dans 10 grandes villes françaises (2000-2025)

Auteurs : AMANI Amine - BOUKHARTA Badr (Groupe Gr04)

Prérequis : Python 3.10 ou plus, Java 17 ou plus (pour Spark), les dépendances Python installées avec pip install -r requirements.txt pyspark (DuckDB et PySpark), et un accès Internet vers archive-api.open-meteo.com. En mode Onyxia (optionnel) : un service jupyter-pyspark, qui fournit Spark, le client mc et les identifiants S3.

Jeu de données : Open-Meteo Historical Weather API (réanalyse ERA5 / ECMWF), données journalières du 2000-01-01 au 2025-12-31 pour 10 villes (Paris, Marseille, Lyon, Toulouse, Nice, Nantes, Montpellier, Strasbourg, Bordeaux, Lille) ; variables Tmax, Tmin, Tmoyenne, précipitations et vent max. URL : https://open-meteo.com/en/docs/historical-weather-api - Licence : CC BY 4.0 (« Weather data by Open-Meteo.com ») - Date de téléchargement : 11/12/2026 - Taille : 3,52 Mo (3 519 427 octets, 10 fichiers JSON, liste dans data/raw/MANIFEST.csv). Les données ne sont pas incluses dans le dépôt : l'étape 1 ci-dessous les télécharge.

Problématique : Le nombre annuel moyen de jours de forte chaleur (Tmax ≥ 30 °C) et de nuits tropicales (Tmin ≥ 20 °C) a-t-il augmenté entre 2000-2012 et 2013-2025 dans les 10 plus grandes villes françaises ? Si oui, de combien de jours par an, et quelles villes sont les plus touchées ?

Chemins S3 : bucket s3://IDENTIFIANT_ONYXIA en mode Onyxia. L'exécution de référence a été faite en mode local (dans un GitHub Codespace) : la même arborescence est alors créée sous data/lake/ à la place du bucket. Préfixes :
- Données brutes : bigdata_project/raw/open_meteo/ (10 fichiers JSON) et bigdata_project/raw/MANIFEST.csv
- Données propres : bigdata_project/processed/daily_clean/ (Parquet, partitionné par ville)
- Rapport qualité : bigdata_project/processed/quality_report/ (CSV)
- Résultat final : bigdata_project/processed/heat_days_comparison/ et heat_days_comparison_csv/
- Résultat annuel : bigdata_project/processed/heat_days_by_year/ et heat_days_by_year_csv/

Procédure de reproduction (Linux, macOS ou GitHub Codespace) :

```bash
# 0. Récupérer le projet et installer les dépendances
git clone https://github.com/amineamani7/bigdata_project.git && cd bigdata_project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pyspark

# Tout le pipeline d'un coup (journaux dans evidence/logs/)
bash src/run_all.sh

# Ou étape par étape
python src/01_download.py        # 1. téléchargement + contrôle de la taille (1 à 5 Mo)
bash src/02_upload_s3.sh         # 2. dépôt dans le stockage (data/lake ou bucket S3)
python src/03_spark_pipeline.py  # 3. Spark : qualité, nettoyage, indicateurs
python src/04_duckdb_verify.py   # 4. vérification DuckDB, doit afficher VERIFICATION OK
python src/05_benchmark.py       # 5. mesures Spark contre DuckDB (x1, x10, x100)
```

Mode Onyxia : dans le terminal du service, lancer export BUCKET=IDENTIFIANT_ONYXIA puis bash src/run_all.sh ; les données sont alors écrites dans le bucket S3 au lieu de data/lake/. Sur macOS, installer Java avec brew install openjdk@17 si java -version échoue.

Relance : chaque étape écrase ses sorties (mode overwrite), on peut donc relancer n'importe laquelle seule, ou tout le script. Pour tout recommencer en local : rm -rf data/. Si les identifiants S3 Onyxia ont expiré (jetons temporaires), redémarrer le service ou recharger les variables AWS depuis « Mon compte, Connexion au stockage ». En local, Spark tourne en mode local ; sur Onyxia, le master est celui du service (on peut le forcer avec export SPARK_MASTER=...).
