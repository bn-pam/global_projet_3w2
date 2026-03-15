# fonctions de mes autres modules de collecte de données

from script_bdd_cat_lrm.main import main as run_get_cat
from meteo_get.main import main as run_meteo
from scrapmag_todb.scraper.main import main_maglist as run_scraping_maglist
from scrapmag_todb.scraper.main import main_magasins as run_scraping_magasins
from get_insee_contours.main import main as run_insee
from datalake_save import save_to_datalake # fonction de sauvegarde sur le Data Lake
from script_big_data.get_parquet_meteo import main as run_meteo_histo # fonction pour générer le fichier parquet météo
from database.main import insert_referentiels as db_insert_referentiels
from database.main import insert_meteo_data as db_insert_data_meteo
from database.main import insert_stats_climat as db_insert_stats_climat # fonction pour remplir la base de données avec les données collectées
from database.db_connection import get_engine # fonction pour se connecter à la base de données
from sqlalchemy import text  # pour exécuter des requêtes SQL brutes avec SQLAlchemy

# imports propres à dagster
from dotenv import load_dotenv  # Importer la fonction pour charger les variables d'environnement depuis le fichier .env
import os
import datetime
from dagster import asset, Definitions, define_asset_job, ScheduleDefinition, AutoMaterializePolicy, multiprocess_executor, AssetSelection
import sys

# imports pour envoyer un email en cas d'erreur
import smtplib
from email.mime.text import MIMEText
from functools import wraps
import logging

# autres imports nécessaires pour instancier l'image de l'API Azure
import subprocess
import requests
import time
from dagster import asset, Definitions, AssetExecutionContext
import random
import string


os.makedirs("data", exist_ok=True) # s'assurer que le répertoire 'data' existe pour stocker les fichiers collectés
today_str = datetime.date.today().strftime('%Y-%m-%d') # format de la date pour les fichiers collectés
load_dotenv()

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# On s'assure que le dossier racine ET le dossier scripts sont dans le PATH
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.abspath(os.path.join(current_dir, '..'))

if parent_dir not in sys.path:
    sys.path.append(parent_dir)
if current_dir not in sys.path:
    sys.path.append(current_dir)

# fonction spécifique pour envoyer un email d'alerte en cas d'erreur
def send_email_alert(subject, body):
    """
    Envoie un email d'alerte en utilisant les credentials stockés
    dans les variables d'environnement.
    """
    # Charger les variables d'environnement
    load_dotenv()
    sender_email = os.getenv("SENDER_EMAIL")
    receiver_email = os.getenv("RECEIVER_EMAIL")
    password = os.getenv("SMTP_PASSWORD") # Pour Gmail, c'est un "mot de passe d'application"
    smtp_server = os.getenv("SMTP_SERVER") # ex: "smtp.gmail.com"
    smtp_port = int(os.getenv("SMTP_PORT", 465))
    print(f"Sender email: {sender_email}", f"Receiver email: {receiver_email}", f"SMTP server: {smtp_server}", f"SMTP port: {smtp_port}")

    if not all([sender_email, receiver_email, password, smtp_server]):
        print("⚠️ Configuration email manquante, impossible d'envoyer l'alerte.")
        return

    # Création du message
    msg = MIMEText(body) # Corps de l'email
    msg['Subject'] = subject # Sujet de l'email
    msg['From'] = sender_email # Expéditeur
    msg['To'] = receiver_email # Destinataire

    try:
        # Connexion au serveur et envoi de l'email
        print(f"Envoi de l'alerte email à {receiver_email}...")
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, password)
            server.send_message(msg)
            print("✅ Alerte email envoyée avec succès.")
    except Exception as e:
        print(f"❌ Échec de l'envoi de l'alerte email : {e}")
        # exc_info=True ajoute la trace complète de l'erreur dans le fichier, très utile
        logging.error(f"Échec de l'envoi de l'alerte email : {e}", exc_info=True)


# la fonction pour l'envoi de l'alerte par email
def alert_on_failure(asset_function):
    """
    Décorateur qui enveloppe une fonction d'asset dans un bloc try...except
    et envoie une alerte email en cas d'échec.
    """
    load_dotenv()

    @wraps(asset_function)
    def wrapper(context, *args, **kwargs):
        # Le nom de l'asset est disponible dans le contexte
        asset_name = context.asset_key.to_user_string()
        try:
            # On exécute la fonction d'asset originale
            result = asset_function(context, *args, **kwargs)
            return result
        except Exception as e:
            # Si une erreur se produit, on envoie l'alerte
            context.log.error(f"Une erreur est survenue dans l'asset '{asset_name}': {e}")

            error_message = f"L'asset '{asset_name}' a échoué.\n\n"
            error_message += f"Erreur : {type(e).__name__}\n"
            error_message += f"Détails : {str(e)}"

            send_email_alert(
                subject=f"🚨 Échec de l'asset Dagster : {asset_name}",
                body=error_message
            )

            # on relance l'erreur pour que Dagster la voie
            raise e

    return wrapper

# asset de test email
@asset
def asset_de_test_email(context):
    """
    Cet asset est conçu pour échouer et tester l'envoi d'email.
    """
    try:
        # On met ici l'erreur pour forcer le déclenchement
        context.log.info("Lancement du test d'échec pour l'alerte email...")
        raise Exception("Ceci est un test volontaire pour l'alerte email.")

    except Exception as e:
        # 1. On construit le message d'erreur
        error_message = (
            f"L'asset '{context.asset_key.to_user_string()}' a échoué.\n\n"
            f"Erreur: {e}"
        )

        # 2. On appelle la fonction d'envoi d'email qui fonctionne
        send_email_alert(
            subject="🚨 Échec du pipeline Dagster",
            body=error_message
        )

        # 3. On relance l'erreur pour que Dagster marque le run comme "Failed"
        raise e

# pour dagster, chaque collecte de données est définie comme un asset Dagster

@asset(group_name="local_files")
@alert_on_failure
def insee_raw_file(context):
    """
    Fichier brut des contours géographiques INSEE, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_insee = run_insee()
    return dict_filepaths_insee

# chaque transfert vers le Data Lake est aussi un asset Dagster
@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()# dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def insee_to_datalake(context, insee_raw_file):
    """
    Transférer le fichier INSEE des contours géographiques vers le Data Lake.
    """
    local_path_insee = insee_raw_file['local_file_path_insee']  # Chemin local du fichier INSEE
    distant_path_insee = insee_raw_file['distant_file_path_insee']  # Chemin distant du fichier INSEE sur le Data Lake
    save_to_datalake(local_path_insee, distant_path_insee)


@asset(group_name="local_files")
@alert_on_failure
def maglist_raw_files(context):
    """
    Fichier brut des listes de magasins, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_maglist = run_scraping_maglist()
    return dict_filepaths_maglist


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def maglist_to_datalake(context, maglist_raw_files):
    """
    Transférer le fichier des listes de magasins vers le Data Lake.
    """
    local_path_maglist = maglist_raw_files['local_file_path_maglist']  # Chemin local du fichier des magasins
    distant_path_maglist = maglist_raw_files['distant_file_path_maglist']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_maglist, distant_path_maglist)


@asset(group_name="local_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def magasins_raw_files(context, maglist_raw_files): # dire à Dagster que cette tâche dépend de la tâche précédente maglist
    """
    Fichier brut des magasins, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_magasins= run_scraping_magasins()
    return dict_filepaths_magasins


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def magasins_to_datalake(context, magasins_raw_files):
    """
    Transférer le fichier des magasins vers le Data Lake.
    """
    local_path_magasins = magasins_raw_files['local_file_path_magasins']  # Chemin local du fichier des magasins
    distant_path_magasins = magasins_raw_files['distant_file_path_magasins']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_magasins, distant_path_magasins)


@asset(group_name="local_files")
@alert_on_failure
def meteo_raw_file(context):
    """
    Fichier brut des données météo, généré localement.
    """

    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_meteo = run_meteo()
    return dict_filepaths_meteo


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()
)
@alert_on_failure
def meteo_to_datalake(context, meteo_raw_file):
    """
    Transférer le fichier de la météo vers le Data Lake.
    """
    local_path_meteo = meteo_raw_file['local_file_path_meteo']  # Chemin local du fichier de la météo
    distant_path_meteo = meteo_raw_file['distant_file_path_meteo']  # Chemin distant du fichier de la météo sur le Data Lake
    save_to_datalake(local_path_meteo, distant_path_meteo)


@asset(group_name="local_files")
@alert_on_failure
def category_raw_file(context):
    """
    Fichier brut des données météo, généré localement.
    """
    # Exécuter le script de collecte qui crée le fichier localement
    dict_filepaths_cat = run_get_cat()
    return dict_filepaths_cat


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager() # dire à Dagster que cette tâche doit être exécutée dès que la tâche parente est exécutée
)
@alert_on_failure
def category_to_datalake(context, category_raw_file):
    """
    Transférer le fichier des magasins vers le Data Lake.
    """
    local_path_category = category_raw_file['local_file_path_category']  # Chemin local du fichier des magasins
    distant_path_category = category_raw_file['distant_file_path_category']  # Chemin distant du fichier des magasins sur le Data Lake
    save_to_datalake(local_path_category, distant_path_category)


@asset(group_name="local_files")
@alert_on_failure
def meteo_parquet_file(context):
    """
    Génération du fichier Parquet pour la météo (Big Data).
    """
    # Note : Si ce script a besoin du résultat de 'meteo_raw_file' (le JSON),
    # il faudrait ajouter meteo_raw_file en argument de cette fonction.
    # Pour l'instant, je l'exécute comme un script indépendant.

    dict_filepaths_parquet = run_meteo_histo()

    # IMPORTANT: Assure-toi que ton script 'get_parquet_meteo.py' retourne bien
    # un dictionnaire avec des clés explicites, par exemple :
    # {'local_file_path_parquet': '...', 'distant_file_path_parquet': '...'}
    return dict_filepaths_parquet


@asset(group_name="datalake_files",
       auto_materialize_policy=AutoMaterializePolicy.eager()
       )
@alert_on_failure
def meteo_parquet_to_datalake(context, meteo_parquet_file):
    """
    Transférer le fichier Parquet Météo vers le Data Lake.
    """
    # J'utilise des noms de clés génériques, adapte-les si ton script renvoie autre chose
    local_path_parquet = meteo_parquet_file.get('local_file_path_parquet')
    distant_path_parquet = meteo_parquet_file.get('distant_file_path_parquet')

    if local_path_parquet and distant_path_parquet:
        save_to_datalake(local_path_parquet, distant_path_parquet)
    else:
        context.log.error("Les chemins de fichiers Parquet n'ont pas été trouvés dans le retour du script.")
        raise ValueError("Chemins de fichiers Parquet manquants.")

@asset(
    group_name="insertion_bdd",
    auto_materialize_policy=AutoMaterializePolicy.eager()
)
@alert_on_failure
def insertion_referentiels(context, category_raw_file, magasins_raw_files, insee_raw_file):
    """
    Insertion des données collectées dans la base de données.
    Cette fonction peut être divisée en plusieurs assets si tu veux plus de granularité.
    """
    context.log.info("Début de l'insertion des données des référentiels dans la base de données...")
    db_insert_referentiels()
    context.log.info("✅ Insertion des données dans la base de données terminée avec succès.")

@asset(
    group_name="insertion_bdd",
    deps=[insertion_referentiels],
    auto_materialize_policy=AutoMaterializePolicy.eager()
)
@alert_on_failure
def insertion_data_meteo(context, meteo_raw_file):
    """
    Insertion des données collectées dans la base de données.
    Cette fonction peut être divisée en plusieurs assets si tu veux plus de granularité.
    """
    context.log.info("Début de l'insertion des données météo quotidiennes dans la base de données...")
    db_insert_data_meteo()
    context.log.info("✅ Insertion des données dans la base de données terminée avec succès.")

@asset(
    group_name="insertion_bdd",
    deps=[insertion_referentiels], # Ta dépendance est ici
    auto_materialize_policy=AutoMaterializePolicy.eager()
)
@alert_on_failure
def asset_stats_climat(context, meteo_parquet_file):
    """
    Asset Dagster qui orchestre l'insertion des stats.
    """
    context.log.info("Début de l'insertion des données historiques météo...")

    # 2. Appelle la fonction SQL (l'alias) et non l'asset lui-même !
    db_insert_stats_climat()

    context.log.info("✅ Insertion terminée avec succès.")

# remplacement de all_local_files_job par des jobs plus spécifiques pour chaque fréquence de collecte, pour plus de clarté et de contrôle
# Job Annuel (INSEE)
insee_job = define_asset_job(
    name="insee_job",
    selection=AssetSelection.assets("insee_raw_file")
)

# Job Semestriel (Historique Météo Parquet)
meteo_histo_job = define_asset_job(
    name="meteo_histo_job",
    selection=AssetSelection.assets("meteo_parquet_file")
)

# Job Hebdomadaire (Magasins et Catégories)
# Note: On groupe les deux car ils ont la même fréquence
weekly_reference_job = define_asset_job(
    name="weekly_reference_job",
    selection=AssetSelection.assets("maglist_raw_files", "category_raw_file")
)

# Job Quotidien (Météo du jour)
daily_meteo_job = define_asset_job(
    name="daily_meteo_job",
    selection=AssetSelection.assets("meteo_raw_file")
)

#Job de sauvegarde vers le Data Lake, qui regroupe tous les fichiers locaux
# Définition d'un job Dagster pour transférer les fichiers vers le Data Lake
all_datalake_files_job = define_asset_job(
    name = "all_datalake_files_job",
    selection = AssetSelection.groups("datalake_files"),
    description = "Transfert des fichiers collectés vers le Data Lake."
)

# Définition d'un job Dagster pour ingérer les fichiers dans la BDD
ingestion_job = define_asset_job(
    name = "ingestion_job",
    selection = AssetSelection.groups("insertion_bdd"),
    description = "Transfert des fichiers collectés vers le Data Lake."
)

# Définition des schedules pour lancer les jobs des fichiers locaux
# 1. INSEE : 1 fois par an (le 1er Janvier à 02h00)
insee_schedule = ScheduleDefinition(
    job=insee_job,
    cron_schedule="0 2 1 1 *",
    execution_timezone="Europe/Paris",
)

# 2. Historique Météo Parquet : 2 fois par an (1er Janvier et 1er Juillet à 02h00)
meteo_histo_schedule = ScheduleDefinition(
    job=meteo_histo_job,
    cron_schedule="0 2 1 1,7 *",
    execution_timezone="Europe/Paris",
)

# 3. Scraping Magasins & Catégories : 1 fois par semaine
# Le "meilleur jour" (moins de trafic) est souvent le Dimanche ou le Lundi très tôt. Ici, j'ai choisi le Lundi à 03h00 du matin.
weekly_schedule = ScheduleDefinition(
    job=weekly_reference_job,
    cron_schedule="0 3 * * 1",
    execution_timezone="Europe/Paris",
)

# 4. Météo quotidienne : Tous les jours à 07h00
daily_meteo_schedule = ScheduleDefinition(
    job=daily_meteo_job,
    cron_schedule="0 7 * * *",
    execution_timezone="Europe/Paris",
)

# job pour relancer le rafraîchissement de l'API Azure tous les jours, après la mise à jour de la BDD
api_daily_refresh_schedule = ScheduleDefinition(
    name="daily_api_deployment_schedule",
    target=AssetSelection.groups("insertion_bdd", "azure_refresh"),
    cron_schedule="30 8 * * *", # Tous les jours à 08h30
    execution_timezone="Europe/Paris",
)

@asset(
    group_name="validation_bdd",
    # On s'assure que toutes les insertions sont FINIES
    deps=[asset_stats_climat, insertion_data_meteo, insertion_referentiels]
)
def validate_database_content(context):
    """
    Vérifie que les tables critiques ne sont pas vides avant le déploiement.
    """
    tables_to_check = ["cat_produits", "conditions_meteo", "data_meteo", "data_meteo_condition",
                       "produit_condition_meteo", "stats_climat", "villes", "magasins"]  # Liste des tables à vérifier
    engine = get_engine()  # Récupère ton moteur SQLAlchemy

    errors = []

    # On utilise un bloc 'with' pour que la connexion se ferme TOUTE SEULE à la fin
    with engine.connect() as conn:
        for table in tables_to_check:
            try:
                # On utilise text() pour protéger la requête
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()  # Récupère directement le premier chiffre

                if count == 0:
                    errors.append(table)
                else:
                    context.log.info(f"✅ Table {table} : {count} lignes détectées.")
            except Exception as e:
                context.log.error(f"❌ Erreur lors du check de la table {table}: {e}")
                errors.append(f"{table} (Erreur SQL)")

    if errors:
        error_msg = f"❌ ALERTE : Données manquantes ou erreurs sur : {', '.join(errors)}"
        context.log.error(error_msg)
        raise Exception(error_msg)  # Bloque le déploiement Azure

    context.log.info("🚀 Validation réussie. Feu vert pour Azure.")


import os
import random
import string
import subprocess
import time
import requests
import json
from dagster import asset, AssetExecutionContext, Definitions, multiprocess_executor

# --- CONFIGURATION (Chargée depuis .env) ---
# Azure
AZ_RESOURCE_GROUP = os.getenv("AZ_RESOURCE_GROUP")
AZ_CONTAINER_NAME = os.getenv("AZ_CONTAINER_NAME")
DNS_LABEL = os.getenv("DNS_LABEL")

# Docker Hub (Pour qu'Azure puisse télécharger l'image privée)
DOCKER_USER = os.getenv("DOCKER_USER")
DOCKER_PASSWORD = os.getenv("DOCKER_PASSWORD")
FULL_IMAGE_NAME = os.getenv("FULL_IMAGE_NAME")  # ex: "monuser/monprojet:v1"

# Variables d'environnement de l'API (à injecter dans le conteneur)
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
API_KEY = os.getenv("API_KEY")
nom_conteneur = os.getenv("nom_conteneur")


def generate_unique_suffix():
    # 1. Génération d'un nom unique pour éviter les conflits "Zombie"
    # On ajoute 4 lettres aléatoires à la fin (ex: catmeteo2-a7b2)
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    unique_suffix = f"{suffix}"
    return unique_suffix

# fonction pour déployer le conteneur de l'API sur Azure
@asset(
    group_name="azure_deploy",
    # On attend que la météo du jour ET l'historique soient en BDD avant de déployer l'API
    deps=["validate_database_content"]
)
def deploy_azure_container(context: AssetExecutionContext):
    """
    Étape 5 : Crée ou met à jour le conteneur Azure via 'az container create'.
    Retourne un tuple (URL, Nom unique) pour l'asset de santé.
    """
    context.log.info(f"🚀 Déploiement du conteneur '{AZ_CONTAINER_NAME}' depuis l'image '{FULL_IMAGE_NAME}'...")

    # NOTE IMPORTANTE SUR 'AZ LOGIN' :
    # Si ce script tourne en local, on suppose que tu as déjà fait 'az login' dans ton terminal.

    suffix = generate_unique_suffix()
    unique_container_name = f"{AZ_CONTAINER_NAME}-{suffix}"
    unique_dns_label = f"{DNS_LABEL}-{suffix}"  # Le DNS doit aussi être unique
    context.log.info(
        f"Nom du conteneur : {unique_container_name}\n"
        f"Nom DNS : {unique_dns_label}")

    # 1. On récupère et on NETTOIE les variables (on enlève les guillemets éventuels)
    def clean(val):
        return val.strip().strip("'").strip('"') if val else ""

    # --- CORRECTION ICI : On utilise des listes simples, pas de json.dumps ---
    env_vars_list = [
        f"DB_HOST={clean(DB_HOST)}",
        f"DB_NAME={clean(DB_NAME)}",
        f"DB_USER={clean(DB_USER)}",
        "DB_DRIVER=ODBC Driver 17 for SQL Server",
        "DB_PORT=1433"
    ]

    secure_env_vars_list = [
        f"DB_PASSWORD={clean(DB_PASSWORD)}",
        f"API_KEY={clean(API_KEY)}"
    ]

    # 3. Construction de la commande de base
    cmd = [
        "az", "container", "create",
        "--resource-group", AZ_RESOURCE_GROUP,
        "--name", unique_container_name,
        "--image", FULL_IMAGE_NAME,
        "--cpu", "1",
        "--memory", "2",
        "--registry-login-server", "index.docker.io",
        "--registry-username", clean(DOCKER_USER),
        "--registry-password", clean(DOCKER_PASSWORD),
        "--dns-name-label", unique_dns_label,
        "--ports", "8000",
        "--os-type", "Linux",
        "--environment-variables"
    ]

    # On ajoute chaque variable d'environnement à la liste cmd
    cmd.extend(env_vars_list)

    # On ajoute les variables sécurisées
    cmd.append("--secure-environment-variables")
    cmd.extend(secure_env_vars_list)

    # Log de la commande (en masquant les secrets)
    context.log.info(f"📦 Tentative de création du conteneur {unique_container_name}...")

    # 6. Exécution
    try:
        # capture_output=True permet de récupérer le message d'erreur d'Azure si ça plante
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        context.log.info("✅ Conteneur créé avec succès.")

    except subprocess.CalledProcessError as e:
        context.log.error("❌ ERREUR FATALE AZURE CLI")
        context.log.error(f"STDERR: {e.stderr}")  # C'est ici que la vraie erreur sera
        raise e

    # 7. Récupération du FQDN (adresse web) du conteneur
    context.log.info("🔍 Récupération de l'adresse FQDN...")
    result_fqdn = subprocess.run(
        ["az", "container", "show", "-g", AZ_RESOURCE_GROUP, "-n", unique_container_name, "--query", "ipAddress.fqdn",
         "-o", "tsv"],
        capture_output=True, text=True, check=True
    )

    fqdn = result_fqdn.stdout.strip()
    api_url = f"http://{fqdn}:8000"  # J'ai corrigé le f-string ici pour la clarté

    context.log.info(f"🌐 Adresse récupérée : {api_url}")

    # ON RETOURNE UN DICTIONNAIRE pour que verify_api_health reçoive les deux infos
    return {"api_url": api_url, "container_name": unique_container_name}


# fonction pour vérifier que l'API déployée répond bien
@asset(group_name="azure_deploy")
def verify_api_health(context: AssetExecutionContext, deploy_azure_container: dict):
    """
    Étape 7 : Vérifie que l'API répond bien via un appel HTTP (équivalent du curl).
    Prend en entrée le dictionnaire retourné par l'asset précédent.
    """
    api_url = deploy_azure_container["api_url"]
    unique_container_name = deploy_azure_container["container_name"]

    url_docs = f"{api_url}/docs"  # On teste la page Swagger/Docs
    context.log.info(f"🩺 Vérification de la santé de l'API sur : {url_docs}")

    # On fait une petite boucle de retry car le conteneur peut mettre 30-60s à démarrer
    max_retries = 10
    wait_seconds = 10

    for i in range(max_retries):
        try:
            response = requests.get(url_docs, timeout=5)
            if response.status_code == 200:
                context.log.info(f"✅ L'API répond parfaitement (Code 200) !")
                return url_docs
            else:
                context.log.warning(f"⚠️ L'API répond avec le code {response.status_code}. Nouvel essai...")
        except requests.exceptions.RequestException as e:
            context.log.warning(
                f"⚠️ Échec de connexion ({e}). Le conteneur {unique_container_name} démarre peut-être... ({i + 1}/{max_retries})")

        time.sleep(wait_seconds)

    raise Exception("❌ L'API n'a pas répondu correctement après plusieurs tentatives.")

@asset(
    group_name="azure_deploy",
    deps=["validate_database_content"]  # Assure-toi que le nom correspond à ton asset de validation
)
def refresh_api_azure(context):
    # 1. Utilise ton nom de conteneur FIXE (défini dans les variables globales)
    # On ne veut plus de suffixe aléatoire ici car on veut garder la MEME instance

    container_name = deploy_azure_container["container_name"]  # Récupère le nom du conteneur créé précédemment
    if not container_name:
        container_name=nom_conteneur  # fallback au nom fixe si jamais le précédent n'est pas disponible
    context.log.info(f"🔄 Redémarrage du conteneur '{container_name}'...")

    try:
        # 2. On tente un RESTART (plus rapide qu'un create)
        subprocess.run(
            ["az", "container", "restart", "--name", container_name, "--resource-group", AZ_RESOURCE_GROUP],
            check=True, capture_output=True, text=True
        )
        context.log.info("✅ Signal de redémarrage envoyé.")

    except subprocess.CalledProcessError as e:
        context.log.error(f"❌ Échec du redémarrage : {e.stderr}")
        # Optionnel : Si le conteneur n'existe pas, on pourrait appeler l'ancien asset de création ici
        raise e

    # 3. Récupération du FQDN (qui ne devrait pas avoir changé)
    result_fqdn = subprocess.run(
        [
            "az", "container", "show",
            "--resource-group", AZ_RESOURCE_GROUP,
            "--name", container_name,
            "--query", "ipAddress.fqdn",
            "--output", "tsv"
        ],
        capture_output=True, text=True, check=True
    )

    fqdn = result_fqdn.stdout.strip()
    api_url = f"http://{fqdn}:8000"

    context.log.info(f"🌐 API disponible à l'adresse : {api_url}")
    return api_url



# ici on déclare les assets Dagster qu'on souhaite utiliser dans le projet
defs = Definitions(
    assets=[
        insee_raw_file,
        insee_to_datalake,
        maglist_raw_files,
        maglist_to_datalake,
        magasins_raw_files,
        magasins_to_datalake,
        meteo_raw_file,
        meteo_to_datalake,
        category_raw_file,
        category_to_datalake,
        meteo_parquet_file,
        meteo_parquet_to_datalake,
        insertion_referentiels,
        insertion_data_meteo,
        asset_stats_climat,
        refresh_api_azure,
        deploy_azure_container,
        verify_api_health,
        validate_database_content,
    ],
    jobs=[
        insee_job,
        meteo_histo_job,
        weekly_reference_job,
        daily_meteo_job,
        all_datalake_files_job,  # Optionnel pour déclencher manuellement le transfert vers le Data Lake
        ingestion_job
    ],
    schedules=[
        insee_schedule,  # Annuel (INSEE)
        meteo_histo_schedule,  # Semestriel (à 3h)
        weekly_schedule,  # Hebdomadaire (Magasins et cats produits)
        daily_meteo_schedule,  # Quotidien (Météo à 7h)
        api_daily_refresh_schedule  # Quotidien (Refresh conteneur Azure à 8h30)
    ],
    executor = multiprocess_executor.configured(
    {
        # 'max_concurrent' nb max de processus que Dagster peut lancer en même temps, bon ratio = nb de cœurs de mon CPU.
        "max_concurrent": 4,
    }
    )
)

if __name__ == "__main__": # Exécuter les fonctions de collecte pour tester le script
    insee_raw_file=insee_raw_file()  # Collecte des données
    insee_to_datalake(insee_raw_file)  # Transfert vers le Data Lake
    print("✅ Collecte et transfert des données INSEE terminés avec succès.")