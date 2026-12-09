# Evidence

Captures numérotées de l'exécution. Chaque capture doit montrer **l'identifiant de l'utilisateur**
et **la date et l'heure** : en mode local, lancer `date; whoami; hostname` juste au-dessus de la
sortie, avec l'horloge du Mac visible. (En mode Onyxia : identifiant / namespace Onyxia.)

| N° | Fichier                    | Contenu attendu                                                                 |
|----|----------------------------|---------------------------------------------------------------------------------|
| 01 | `01_environnement.png`     | `date; whoami; hostname; python3 --version; java -version`                       |
| 02 | `02_download.png`          | Sortie de `01_download.py` (taille totale du brut entre 1 et 5 Mo)               |
| 03 | `03_stockage_raw.png`      | Contenu de `data/lake/bigdata_project/raw/` (Finder ou `ls -lR`)                 |
| 04 | `04_spark_run.png`         | Fin de `03_spark_pipeline.py` : tableau final + temps par étape                  |
| 05 | `05_spark_ui.png`          | Spark UI, onglet Jobs (`KEEP_SPARK_UI=1 python src/03_spark_pipeline.py`, puis http://localhost:4040) |
| 06 | `06_stockage_processed.png`| Contenu de `data/lake/bigdata_project/processed/`                               |
| 07 | `07_duckdb_verify.png`     | Sortie de `04_duckdb_verify.py` avec « VERIFICATION OK »                         |
| 08 | `08_benchmark.png`         | Sortie de `05_benchmark.py` (Spark vs DuckDB, ×1 / ×10 / ×100)                   |

Les journaux texte complets sont dans `evidence/logs/` (générés par `bash src/run_all.sh`).
