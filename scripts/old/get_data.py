from __future__ import annotations
import pendulum
from airflow.models.dag import DAG
from airflow.operators.python import PythonOperator
import os
import sys

# Ajouter le répertoire 'scripts' au PYTHONPATH pour que les scripts puissent être importés
# C'est une bonne pratique si vos scripts ne sont pas dans le même dossier que le DAG
# Ou si vous les déployez dans un dossier 'dags/scripts'
# Si votre environnement Airflow est basé sur Docker ou Kubernetes,
# assurez-vous que 'scripts' est accessible par les workers.
# Par exemple, si 'scripts' est au même niveau que 'dags' dans /opt/airflow
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))

# Importer les fonctions main de vos scripts
from meteo_get import main as run_meteo_script
from get_insee_contours import main as run_insee_script
from scrapmag_todb.scraper import main as run_scraping_script

with DAG(
    dag_id="data_orchestration_pipeline",
    start_date=pendulum.datetime(2023, 1, 1, tz="UTC"),
    schedule=None, # Déclenchement manuel pour l'instant, ou utilisez "@daily", "0 0 * * *"
    catchup=False,
    tags=["data_ingestion", "pipeline", "collecte"],
    doc_md="""
    ### Pipeline d'Orchestration des Données
    Ce DAG orchestre la collecte de données depuis différentes sources
    (Météo, INSEE, Scraping) en parallèle, puis une étape d'ingestion
    unique vers une base de données relationnelle.
    """,
) as dag:
    # Tâche pour récupérer les données météo
    task_get_meteo = PythonOperator(
        task_id="get_meteo_data",
        python_callable=run_meteo_script,
    )

    # Tâche pour récupérer le fichier INSEE
    task_get_insee = PythonOperator(
        task_id="get_insee_data",
        python_callable=run_insee_script,
    )

    # Tâche pour scraper les adresses de magasins
    task_get_scraping = PythonOperator(
        task_id="get_scraping_data",
        python_callable=run_scraping_script,
    )

    # Note : Le script de récupération de données Azure (BDD meteo) sera ajouté ici plus

"""""""""
    # Tâche pour l'ingestion de toutes les données
    # Cette tâche dépend de la réussite des tâches de collecte précédentes
    task_ingest_all = PythonOperator(
        task_id="ingest_all_data_to_db",
        python_callable=run_ingestion_script,
    )


    # Définir l'ordre des tâches (les dépendances)
    # Les tâches de collecte s'exécutent en parallèle, puis l'ingestion commence


    [task_get_meteo, task_get_insee, task_get_scraping]
    # >> task_ingest_all  # Décommenter si vous ajoutez la tâche d'ingestion

"""""""""