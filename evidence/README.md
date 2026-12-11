Evidence

Captures numérotées de l'exécution. Chaque capture montre l'identifiant de l'utilisateur et la date et l'heure : en mode local, lancer date; whoami; hostname juste au-dessus de la sortie, avec l'horloge de l'ordinateur visible (en mode Onyxia : identifiant ou namespace Onyxia).

- 01_environnement.png : date; whoami; hostname; python3 --version; java -version
- 02_download.png : téléchargement des données brutes (taille totale entre 1 et 5 Mo)
- 03_stockage_raw.png : contenu de data/lake/bigdata_project/raw/ (ls -lR)
- 04_spark_run.png : exécution de 03_spark_pipeline.py
- 05_spark_ui.png : exécution de Spark (KEEP_SPARK_UI=1 python src/03_spark_pipeline.py garde l'interface Spark ouverte sur le port 4040)
- 06_stockage_processed.png : contenu de data/lake/bigdata_project/processed/ (ls -lR)
- 07_duckdb_verify.png : sortie de 04_duckdb_verify.py avec « VERIFICATION OK »
- 08_benchmark.png : exécution du pipeline et contenu final du stockage

Les journaux texte complets d'une exécution de bout en bout sont dans evidence/logs/ (générés par bash src/run_all.sh).
