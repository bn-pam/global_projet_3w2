# fonctions de mes autres modules de collecte de données

from script_bdd_cat_lrm.main import main as run_get_cat
from meteo_get.main import main as run_meteo
from scrapmag_todb.scraper.main import main_maglist as run_scraping_maglist
from scrapmag_todb.scraper.main import main_magasins as run_scraping_magasins
from get_insee_contours.main import main as run_insee
from datalake_save import save_to_datalake # fonction de sauvegarde sur le Data Lake
from script_big_data.get_parquet_meteo import main as run_meteo_histo # fonction pour générer le fichier parquet météo
from database.main import main as run_bdd # fonction pour remplir la base de données avec les données collectées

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
import os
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
def insertion_bdd(context,
                  insee_raw_file,
                  magasins_raw_files,
                  meteo_raw_file,
                  category_raw_file,
                  meteo_parquet_file):
    """
    Insertion des fichiers locaux en bdd.
    """
    context.log.info("Tous les fichiers locaux ont été récupérés, lancement de l'insertion.")
    # Exécuter le script de d'ingestion qui traite et insère les données dans la BDD
    run_bdd()

# Définition d'un job Dagster pour exécuter les assets
all_local_files_job = define_asset_job(
    name = "all_local_files_job",
    selection = AssetSelection.groups("local_files"),
    description = "Collecte des fichiers locaux pour les données INSEE, magasins, météo et catégories."
)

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

# Définition d'un schedule pour exécuter le job pour local files de manière récurrente (11h30 chaque jour)
cron_local_files = ScheduleDefinition(
    job=all_local_files_job,
    cron_schedule="30 11 * * *",  # Exécuter tous les jours à 13h
    execution_timezone="Europe/Paris"  # Fuseau horaire pour l'exécution
)

"""
# Définition d'un schedule pour transférer les fichiers vers le Data Lake, seulement si des fichiers ont été collectés
cron_datalake_files = ScheduleDefinition(
    job=all_datalake_files_job,
    cron_schedule="0 14 * * *",  # Exécuter tous les jours à 14h
    execution_timezone="Europe/Paris"  # Fuseau horaire pour l'exécution
)
"""

"""
# Définition d'un capteur pour déclencher le job de collecte des fichiers locaux
@sensor(job=all_datalake_files_job, minimum_interval_seconds=60*60*24)  # Vérifier toutes les 24 heures

"""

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

# fonction pour déployer le conteneur de l'API sur Azure
@asset(group_name="azure_deploy")
def deploy_azure_container(context: AssetExecutionContext) -> str:
    """
    Étape 5 : Crée ou met à jour le conteneur Azure via 'az container create'.
    Retourne le FQDN (l'adresse web) du conteneur.
    """
    context.log.info(f"🚀 Déploiement du conteneur '{AZ_CONTAINER_NAME}' depuis l'image '{FULL_IMAGE_NAME}'...")

    # NOTE IMPORTANTE SUR 'AZ LOGIN' :
    # Si ce script tourne en local, on suppose que tu as déjà fait 'az login' dans ton terminal.
    # Si c'est sur un serveur CI/CD, il faudrait ajouter une étape d'auth par Service Principal.

    # Construction de la commande 'az container create'
    # L'utilisation d'une liste [] protège tes mots de passe avec des '$' (pas besoin de single quotes manuelles)

    # 1. Génération d'un nom unique pour éviter les conflits "Zombie"
    # On ajoute 4 lettres aléatoires à la fin (ex: catmeteo2-a7b2)
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
    unique_container_name = f"{AZ_CONTAINER_NAME}-{suffix}"
    unique_dns_label = f"{DNS_LABEL}-{suffix}"  # Le DNS doit aussi être unique
    context.log.info(f"🆕 Nom unique généré pour ce déploiement : {unique_container_name}")


    # 1. On récupère et on NETTOIE les variables (on enlève les guillemets éventuels)
    def clean(val):
        return val.strip().strip("'").strip('"') if val else ""

    # Variables standards (visibles dans le portail Azure)
    # 3. Construction de la commande de base
    cmd = [
        "az", "container", "create",
        "--resource-group", AZ_RESOURCE_GROUP,
        "--name", unique_container_name,
        "--image", FULL_IMAGE_NAME,
        "--cpu", "1",
        "--memory", "2",  # Si ça plante encore, essayez "2.0"
        "--registry-login-server", "index.docker.io",
        "--registry-username", clean(DOCKER_USER),
        "--registry-password", clean(DOCKER_PASSWORD),
        "--dns-name-label", unique_dns_label,
        "--ports", "8000",
        "--os-type", "Linux"
    ]

    # 4. Ajout des variables standards (--environment-variables)
    # Azure attend : KEY=VALUE KEY2=VALUE
    # On passe chaque paire comme un élément distinct de la liste.
    cmd.append("--environment-variables")

    # Notez l'absence de guillemets autour de la valeur, même pour le Driver avec espaces !
    cmd.append(f"DB_HOST={clean(DB_HOST)}")
    cmd.append(f"DB_NAME={clean(DB_NAME)}")
    cmd.append(f"DB_USER={clean(DB_USER)}")
    cmd.append(f"DB_DRIVER=ODBC Driver 17 for SQL Server")  # Python va gérer les espaces ici
    cmd.append(f"DB_PORT=1433")

    # 5. Ajout des variables sécurisées (--secure-environment-variables)
    # C'est vital pour les mots de passe avec des caractères spéciaux
    cmd.append("--secure-environment-variables")
    cmd.append(f"DB_PASSWORD={clean(DB_PASSWORD)}")
    cmd.append(f"API_KEY={clean(API_KEY)}")

    # Log de la commande (en masquant les secrets) pour débugger
    debug_cmd = cmd.copy()
    try:
        # On masque grossièrement pour les logs
        idx_pass = debug_cmd.index("--registry-password")
        debug_cmd[idx_pass + 1] = "*****"
        idx_secure = debug_cmd.index("--secure-environment-variables")
        debug_cmd[idx_secure + 1] = "DB_PASSWORD=*****"
        debug_cmd[idx_secure + 2] = "API_KEY=*****"
        context.log.info(f"Commande exécutée : {' '.join(debug_cmd)}")
    except:
        pass

    # 6. Exécution
    try:
        # capture_output=True permet de récupérer le message d'erreur d'Azure si ça plante
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        context.log.info("✅ Conteneur créé avec succès.")

    except subprocess.CalledProcessError as e:
        context.log.error("❌ ERREUR FATALE AZURE CLI")
        context.log.error(f"STDOUT: {e.stdout}")
        context.log.error(f"STDERR: {e.stderr}")  # C'est ici que la vraie erreur sera
        raise e

    # 7. Récupération du FQDN (adresse web) du conteneur
    context.log.info("🔍 Récupération de l'adresse FQDN...")
    result_fqdn = subprocess.run(
        [
            "az", "container", "show",
            "--resource-group", AZ_RESOURCE_GROUP,
            "--name", unique_container_name,
            "--query", "ipAddress.fqdn",
            "--output", "tsv"
        ],
        capture_output=True,
        text=True,
        check=True
    )

    fqdn = result_fqdn.stdout.strip()
    api_url = f"http://{fqdn}:8000"

    context.log.info(f"🌐 Adresse récupérée : {api_url}")
    return api_url


# fonction pour vérifier que l'API déployée répond bien
@asset(group_name="azure_deploy")
def verify_api_health(context: AssetExecutionContext, deploy_azure_container: str):
    """
    Étape 7 : Vérifie que l'API répond bien via un appel HTTP (équivalent du curl).
    Prend en entrée l'URL retournée par l'asset précédent.
    """
    url_docs = f"{deploy_azure_container}/docs"  # On teste la page Swagger/Docs
    context.log.info(f"🩺 Vérification de la santé de l'API sur : {url_docs}")

    # On fait une petite boucle de retry car le conteneur peut mettre 30-60s à démarrer
    max_retries = 5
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
                f"⚠️ Échec de connexion ({e}). Le conteneur démarre peut-être... ({i + 1}/{max_retries})")

        time.sleep(wait_seconds)

    raise Exception("❌ L'API n'a pas répondu correctement après plusieurs tentatives.")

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
        insertion_bdd,
        deploy_azure_container,
        verify_api_health
    ],
    jobs = [all_local_files_job],  # Ajouter les jobs définis
    schedules = [cron_local_files],  # Ajouter les schedules définis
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